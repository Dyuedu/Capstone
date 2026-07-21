-- =============================================================================
-- Refactor: drop operation_groups, vehicle-centric assignment, booking_roster_accompanying
-- Baseline: scripts/public_backup.sql
--
-- Thay đổi chính:
--   1. Bỏ bảng operation_groups và booking_roster_students.operation_group_id
--   2. Học sinh gán xe qua operation_vehicle_rosters (migrate từ group → vehicle)
--   3. HDV / tracker gán trên operation_vehicles
--   4. GV (và sau này PH đi cùng, HDV import) qua booking_roster_accompanying
--   5. tour_media.group_id → operation_vehicle_id
--
-- Chạy trên DB đã restore từ public_backup.sql (hoặc schema tương đương V44).
-- Khuyến nghị: backup trước khi chạy.
--
-- Usage:
--   psql -U <user> -d <database> -f scripts/refactor_drop_operation_groups.sql
-- =============================================================================

BEGIN;

-- ---------------------------------------------------------------------------
-- 1. Mở rộng operation_vehicles (hub vận hành theo xe)
-- ---------------------------------------------------------------------------
ALTER TABLE public.operation_vehicles
ADD COLUMN IF NOT EXISTS tour_guide_profile_id uuid,
ADD COLUMN IF NOT EXISTS tracker_device_code character varying(50);

COMMENT ON COLUMN public.operation_vehicles.tour_guide_profile_id IS 'HDV phụ trách xe (user_profiles.id, role_type=TOUR_GUIDE).';

COMMENT ON COLUMN public.operation_vehicles.tracker_device_code IS 'Mã thiết bị GPS gắn xe (lookup gps_devices.device_code).';

ALTER TABLE public.operation_vehicles
DROP CONSTRAINT IF EXISTS fk_operation_vehicles_guide;

ALTER TABLE public.operation_vehicles
ADD CONSTRAINT fk_operation_vehicles_guide FOREIGN KEY (tour_guide_profile_id) REFERENCES public.user_profiles (id) ON DELETE SET NULL;

-- Copy HDV + tracker từ operation_groups sang xe (nếu có dữ liệu legacy)
UPDATE public.operation_vehicles ov
SET
    tour_guide_profile_id = COALESCE(
        ov.tour_guide_profile_id,
        og.tour_guide_profile_id
    ),
    tracker_device_code = COALESCE(
        ov.tracker_device_code,
        og.tracker_device_code
    ),
    updated_at = now()
FROM public.operation_groups og
WHERE
    og.operation_vehicle_id = ov.id
    AND (
        og.tour_guide_profile_id IS NOT NULL
        OR og.tracker_device_code IS NOT NULL
    );

-- ---------------------------------------------------------------------------
-- 2. Migrate học sinh: operation_group_id → operation_vehicle_rosters
-- ---------------------------------------------------------------------------
INSERT INTO
    public.operation_vehicle_rosters (
        id,
        operation_plan_id,
        operation_vehicle_id,
        roster_student_id,
        assigned_by_account_id,
        active,
        assigned_at,
        created_at,
        updated_at
    )
SELECT
    gen_random_uuid (),
    brs.operation_plan_id,
    og.operation_vehicle_id,
    brs.id,
    NULL,
    true,
    now(),
    now(),
    now()
FROM public.booking_roster_students brs
    JOIN public.operation_groups og ON og.id = brs.operation_group_id
WHERE
    brs.operation_group_id IS NOT NULL
    AND og.operation_vehicle_id IS NOT NULL
    AND brs.roster_status = 'ACTIVE'
    AND NOT EXISTS (
        SELECT 1
        FROM public.operation_vehicle_rosters ovr
        WHERE
            ovr.operation_plan_id = brs.operation_plan_id
            AND ovr.roster_student_id = brs.id
            AND ovr.active = true
    );

-- ---------------------------------------------------------------------------
-- 3. Tạo booking_roster_accompanying (người lớn đi chuyến: GV, PH đi cùng, HDV import)
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS public.booking_roster_accompanying (
    id uuid DEFAULT gen_random_uuid () NOT NULL,
    school_id uuid NOT NULL,
    import_batch_id uuid NOT NULL,
    operation_plan_id uuid NOT NULL,
    row_number integer,
    participant_role character varying(30) NOT NULL,
    full_name_encrypted character varying(512) NOT NULL,
    full_name_masked character varying(160),
    phone_encrypted character varying(255),
    phone_masked character varying(20),
    phone_hash character varying(128),
    accompanying_identity_hash character varying(128) NOT NULL,
    assigned_class_name character varying(80),
    operation_vehicle_id uuid,
    roster_status character varying(32) DEFAULT 'ACTIVE'::character varying NOT NULL,
    account_provision_status character varying(30) DEFAULT 'PENDING'::character varying NOT NULL,
    retention_expires_at timestamp with time zone NOT NULL,
    anonymized_at timestamp with time zone,
    account_id uuid,
    user_profile_id uuid,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT booking_roster_accompanying_pkey PRIMARY KEY (id),
    CONSTRAINT chk_accompanying_role CHECK (
        (participant_role)::text = ANY (
            ARRAY[
                'TEACHER'::character varying,
                'ACCOMPANYING_PARENT'::character varying,
                'TOUR_GUIDE'::character varying,
                'MEDICAL_STAFF'::character varying
            ]::text []
        )
    ),
    CONSTRAINT chk_accompanying_roster_status CHECK (
        (roster_status)::text = ANY (
            ARRAY[
                'ACTIVE'::character varying,
                'WITHDRAWN'::character varying,
                'ANONYMIZED'::character varying,
                'DELETED'::character varying
            ]::text []
        )
    ),
    CONSTRAINT chk_accompanying_provision_status CHECK (
        (account_provision_status)::text = ANY (
            ARRAY[
                'PENDING'::character varying,
                'PROVISIONED'::character varying,
                'LINKED_EXISTING'::character varying,
                'FAILED'::character varying,
                'NOT_REQUIRED'::character varying
            ]::text []
        )
    )
);

COMMENT ON TABLE public.booking_roster_accompanying IS 'Người lớn đi chuyến (GV trường cử, PH đi cùng, HDV khai trong roster). PII mã hoá; gán xe qua operation_vehicle_id.';

-- Nếu bảng đã tồn tại từ V50 cũ (có operation_group_id), chuẩn hoá schema
ALTER TABLE public.booking_roster_accompanying
ADD COLUMN IF NOT EXISTS operation_plan_id uuid,
ADD COLUMN IF NOT EXISTS row_number integer,
ADD COLUMN IF NOT EXISTS phone_hash character varying(128),
ADD COLUMN IF NOT EXISTS accompanying_identity_hash character varying(128),
ADD COLUMN IF NOT EXISTS operation_vehicle_id uuid,
ADD COLUMN IF NOT EXISTS account_provision_status character varying(30) DEFAULT 'PENDING'::character varying;

ALTER TABLE public.booking_roster_accompanying
DROP CONSTRAINT IF EXISTS fk_accompanying_operation_group;

ALTER TABLE public.booking_roster_accompanying
DROP COLUMN IF EXISTS operation_group_id;

-- FK + indexes
ALTER TABLE public.booking_roster_accompanying
DROP CONSTRAINT IF EXISTS fk_accompanying_school,
DROP CONSTRAINT IF EXISTS fk_accompanying_import_batch,
DROP CONSTRAINT IF EXISTS fk_accompanying_plan,
DROP CONSTRAINT IF EXISTS fk_accompanying_vehicle,
DROP CONSTRAINT IF EXISTS fk_accompanying_account,
DROP CONSTRAINT IF EXISTS fk_accompanying_user_profile;

ALTER TABLE public.booking_roster_accompanying
ADD CONSTRAINT fk_accompanying_school FOREIGN KEY (school_id) REFERENCES public.schools (id) ON DELETE CASCADE,
ADD CONSTRAINT fk_accompanying_import_batch FOREIGN KEY (import_batch_id) REFERENCES public.roster_import_batches (id),
ADD CONSTRAINT fk_accompanying_plan FOREIGN KEY (operation_plan_id) REFERENCES public.operation_plans (id) ON DELETE CASCADE,
ADD CONSTRAINT fk_accompanying_vehicle FOREIGN KEY (operation_vehicle_id) REFERENCES public.operation_vehicles (id) ON DELETE SET NULL,
ADD CONSTRAINT fk_accompanying_account FOREIGN KEY (account_id) REFERENCES public.accounts (id) ON DELETE SET NULL,
ADD CONSTRAINT fk_accompanying_user_profile FOREIGN KEY (user_profile_id) REFERENCES public.user_profiles (id) ON DELETE SET NULL;

CREATE INDEX IF NOT EXISTS idx_accompanying_school ON public.booking_roster_accompanying USING btree (school_id);

CREATE INDEX IF NOT EXISTS idx_accompanying_batch ON public.booking_roster_accompanying USING btree (import_batch_id);

CREATE INDEX IF NOT EXISTS idx_accompanying_plan ON public.booking_roster_accompanying USING btree (operation_plan_id);

CREATE INDEX IF NOT EXISTS idx_accompanying_vehicle ON public.booking_roster_accompanying USING btree (operation_vehicle_id);

CREATE INDEX IF NOT EXISTS idx_accompanying_phone_hash ON public.booking_roster_accompanying USING btree (phone_hash);

CREATE UNIQUE INDEX IF NOT EXISTS uq_accompanying_identity_per_plan ON public.booking_roster_accompanying (
    operation_plan_id,
    accompanying_identity_hash
)
WHERE
    roster_status = 'ACTIVE';

-- Migrate GV text từ operation_groups → accompanying (PII plain → encrypted field tạm thời;
-- ứng dụng nên re-import hoặc re-encrypt qua roster service)
INSERT INTO
    public.booking_roster_accompanying (
        id,
        school_id,
        import_batch_id,
        operation_plan_id,
        row_number,
        participant_role,
        full_name_encrypted,
        full_name_masked,
        phone_encrypted,
        phone_masked,
        accompanying_identity_hash,
        operation_vehicle_id,
        roster_status,
        account_provision_status,
        retention_expires_at,
        user_profile_id,
        account_id,
        created_at,
        updated_at
    )
SELECT
    gen_random_uuid (),
    b.school_id,
    COALESCE(
        (
            SELECT rib.id
            FROM public.roster_import_batches rib
            WHERE
                rib.booking_id = op.booking_id
            ORDER BY rib.started_at DESC
            LIMIT 1
        ),
        (
            SELECT rib.id
            FROM public.roster_import_batches rib
            WHERE
                rib.school_id = b.school_id
            ORDER BY rib.started_at DESC
            LIMIT 1
        )
    ),
    og.operation_plan_id,
    0,
    'TEACHER',
    COALESCE(og.teacher_name, 'Unknown'),
    LEFT(
        COALESCE(og.teacher_name, 'Unknown'),
        160
    ),
    og.teacher_phone,
    LEFT(
        COALESCE(og.teacher_phone, ''),
        20
    ),
    md5(
        'TEACHER|' || COALESCE(og.teacher_phone, '') || '|' || COALESCE(og.teacher_name, '') || '|' || og.id::text
    ),
    og.operation_vehicle_id,
    'ACTIVE',
    'PENDING',
    now() + interval '7 years',
    NULL,
    NULL,
    og.created_at,
    og.updated_at
FROM public.operation_groups og
    JOIN public.operation_plans op ON op.id = og.operation_plan_id
    JOIN public.bookings b ON b.id = op.booking_id
WHERE (
        og.teacher_name IS NOT NULL
        OR og.teacher_phone IS NOT NULL
    )
    AND NOT EXISTS (
        SELECT 1
        FROM public.booking_roster_accompanying a
        WHERE
            a.operation_plan_id = og.operation_plan_id
            AND a.participant_role = 'TEACHER'
            AND a.operation_vehicle_id IS NOT DISTINCT FROM og.operation_vehicle_id
            AND a.full_name_encrypted = COALESCE(og.teacher_name, 'Unknown')
    )
    AND COALESCE(
        (
            SELECT rib.id
            FROM public.roster_import_batches rib
            WHERE
                rib.booking_id = op.booking_id
            ORDER BY rib.started_at DESC
            LIMIT 1
        ),
        (
            SELECT rib.id
            FROM public.roster_import_batches rib
            WHERE
                rib.school_id = b.school_id
            ORDER BY rib.started_at DESC
            LIMIT 1
        )
    ) IS NOT NULL;

-- Migrate HDV đã gán trên group → accompanying row (link profile có sẵn)
INSERT INTO
    public.booking_roster_accompanying (
        id,
        school_id,
        import_batch_id,
        operation_plan_id,
        row_number,
        participant_role,
        full_name_encrypted,
        full_name_masked,
        phone_encrypted,
        phone_masked,
        phone_hash,
        accompanying_identity_hash,
        operation_vehicle_id,
        roster_status,
        account_provision_status,
        retention_expires_at,
        user_profile_id,
        account_id,
        created_at,
        updated_at
    )
SELECT
    gen_random_uuid (),
    b.school_id,
    (
        SELECT rib.id
        FROM public.roster_import_batches rib
        WHERE
            rib.booking_id = op.booking_id
        ORDER BY rib.started_at DESC
        LIMIT 1
    ),
    og.operation_plan_id,
    0,
    'TOUR_GUIDE',
    COALESCE(
        a.full_name,
        up.full_name,
        'Tour Guide'
    ),
    LEFT(
        COALESCE(
            a.full_name,
            up.full_name,
            'Tour Guide'
        ),
        160
    ),
    a.phone_number,
    LEFT(
        COALESCE(a.phone_number, ''),
        20
    ),
    NULL,
    md5(
        'TOUR_GUIDE|' || og.tour_guide_profile_id::text || '|' || og.id::text
    ),
    og.operation_vehicle_id,
    'ACTIVE',
    'LINKED_EXISTING',
    now() + interval '7 years',
    og.tour_guide_profile_id,
    up.account_id,
    og.created_at,
    og.updated_at
FROM
    public.operation_groups og
    JOIN public.operation_plans op ON op.id = og.operation_plan_id
    JOIN public.bookings b ON b.id = op.booking_id
    JOIN public.user_profiles up ON up.id = og.tour_guide_profile_id
    LEFT JOIN public.accounts a ON a.id = up.account_id
WHERE
    og.tour_guide_profile_id IS NOT NULL
    AND EXISTS (
        SELECT 1
        FROM public.roster_import_batches rib
        WHERE
            rib.booking_id = op.booking_id
    )
    AND NOT EXISTS (
        SELECT 1
        FROM public.booking_roster_accompanying x
        WHERE
            x.operation_plan_id = og.operation_plan_id
            AND x.participant_role = 'TOUR_GUIDE'
            AND x.user_profile_id = og.tour_guide_profile_id
            AND x.operation_vehicle_id IS NOT DISTINCT FROM og.operation_vehicle_id
    );

-- ---------------------------------------------------------------------------
-- 4. tour_media: group_id (operation_groups) → operation_vehicle_id
-- ---------------------------------------------------------------------------
ALTER TABLE public.tour_media
ADD COLUMN IF NOT EXISTS operation_vehicle_id uuid;

UPDATE public.tour_media tm
SET
    operation_vehicle_id = og.operation_vehicle_id
FROM public.operation_groups og
WHERE
    tm.group_id = og.id
    AND tm.operation_vehicle_id IS NULL;

COMMENT ON COLUMN public.tour_media.operation_vehicle_id IS 'Xe vận hành (operation_vehicles.id). Thay thế group_id legacy.';

ALTER TABLE public.tour_media DROP COLUMN IF EXISTS group_id;

CREATE INDEX IF NOT EXISTS idx_tour_media_operation_vehicle ON public.tour_media USING btree (operation_vehicle_id);

-- ---------------------------------------------------------------------------
-- 5. Drop operation_groups và cột operation_group_id trên roster học sinh
-- ---------------------------------------------------------------------------
ALTER TABLE public.booking_roster_students
DROP CONSTRAINT IF EXISTS fk_brs_operation_group;

ALTER TABLE public.booking_roster_students
DROP COLUMN IF EXISTS operation_group_id;

DROP INDEX IF EXISTS idx_operation_groups_plan;

ALTER TABLE public.operation_groups
DROP CONSTRAINT IF EXISTS fk_operation_groups_guide,
DROP CONSTRAINT IF EXISTS operation_groups_operation_plan_id_fkey,
DROP CONSTRAINT IF EXISTS operation_groups_operation_vehicle_id_fkey;

DROP TABLE IF EXISTS public.operation_groups;

-- ---------------------------------------------------------------------------
-- 6. parent_links: thêm tham chiếu accompanying (quyền PH đi cùng theo chuyến)
-- ---------------------------------------------------------------------------
ALTER TABLE public.parent_links
ADD COLUMN IF NOT EXISTS roster_accompanying_id uuid;

ALTER TABLE public.parent_links
DROP CONSTRAINT IF EXISTS fk_parent_links_roster_accompanying;

ALTER TABLE public.parent_links
ADD CONSTRAINT fk_parent_links_roster_accompanying FOREIGN KEY (roster_accompanying_id) REFERENCES public.booking_roster_accompanying (id) ON DELETE SET NULL;

CREATE INDEX IF NOT EXISTS idx_parent_links_roster_accompanying ON public.parent_links USING btree (roster_accompanying_id);

COMMENT ON COLUMN public.parent_links.roster_accompanying_id IS 'PH đi cùng đoàn (booking_roster_accompanying.id), link_type=TRIP.';

COMMIT;

-- =============================================================================
-- Verify (chạy thủ công sau migration)
-- =============================================================================
-- SELECT COUNT(*) FROM operation_groups;  -- should fail: relation does not exist
-- SELECT column_name FROM information_schema.columns
--  WHERE table_name = 'booking_roster_students' AND column_name = 'operation_group_id';  -- 0 rows
-- SELECT COUNT(*) FROM booking_roster_accompanying;
-- SELECT COUNT(*) FROM operation_vehicle_rosters WHERE active = true;