-- =============================================================================
-- Supabase SQL Editor — Bước 2: xóa file recording/VOD livestream
-- Chạy SAU scripts/supabase_export_livestream_s3_keys.sql
-- Trước scripts/supabase_remove_livestream.sql (PHẦN B)
--
-- File thật nằm trên AWS S3 (bucket trong document_metadata, thường ventourkid-dev).
-- Supabase SQL không gọi AWS S3 API — PHẦN B thử Supabase Storage; nếu skip hết
-- thì copy kết quả PHẦN A sang AWS S3 Console và xóa thủ công.
-- =============================================================================


-- =============================================================================
-- PHẦN A — Danh sách object cần xóa (chạy trước, xem tab Results)
-- =============================================================================

WITH default_bucket AS (
    SELECT COALESCE(
        (
            SELECT dm.bucket_name
            FROM document_metadata dm
            WHERE dm.object_key LIKE 'recordings/%'
            LIMIT 1
        ),
        (
            SELECT dm.bucket_name
            FROM document_metadata dm
            ORDER BY dm.created_at DESC
            LIMIT 1
        ),
        'ventourkid-dev'
    ) AS bucket_name
),
livestream_objects AS (
    SELECT DISTINCT
        db.bucket_name,
        btrim(ls.s3_url) AS object_key,
        'livestream_sessions' AS source
    FROM livestream_sessions ls
    CROSS JOIN default_bucket db
    WHERE ls.s3_url IS NOT NULL
      AND btrim(ls.s3_url) <> ''

    UNION

    SELECT DISTINCT
        dm.bucket_name,
        dm.object_key,
        'tour_media_vod' AS source
    FROM tour_media tm
    JOIN document_metadata dm ON dm.id = tm.document_metadata_id
    WHERE tm.interactions->>'source' = 'LIVESTREAM_VOD'
       OR tm.interactions ? 'livestreamSessionId'
)
SELECT
    bucket_name,
    object_key,
    source,
    format('s3://%s/%s', bucket_name, object_key) AS s3_uri
FROM livestream_objects
ORDER BY source, object_key;


-- =============================================================================
-- PHẦN B — Xóa object (chạy sau PHẦN A)
--
-- 1) Nếu bucket nằm trong Supabase Storage → DELETE storage.objects thành công.
-- 2) Nếu bucket là AWS S3 ngoài Supabase → 0 dòng xóa; dùng s3_uri ở PHẦN A
--    trên AWS Console (bucket ventourkid-dev → tìm prefix recordings/).
-- =============================================================================

BEGIN;

DO $$
DECLARE
    rec RECORD;
    storage_deleted int := 0;
    storage_missing int := 0;
BEGIN
    IF to_regclass('storage.objects') IS NULL THEN
        RAISE NOTICE 'Schema storage.objects không tồn tại — bỏ qua Supabase Storage, xóa thủ công trên AWS S3 Console.';
        RETURN;
    END IF;

    FOR rec IN
        WITH default_bucket AS (
            SELECT COALESCE(
                (
                    SELECT dm.bucket_name
                    FROM document_metadata dm
                    WHERE dm.object_key LIKE 'recordings/%'
                    LIMIT 1
                ),
                (
                    SELECT dm.bucket_name
                    FROM document_metadata dm
                    ORDER BY dm.created_at DESC
                    LIMIT 1
                ),
                'ventourkid-dev'
            ) AS bucket_name
        ),
        livestream_objects AS (
            SELECT DISTINCT db.bucket_name, btrim(ls.s3_url) AS object_key
            FROM livestream_sessions ls
            CROSS JOIN default_bucket db
            WHERE ls.s3_url IS NOT NULL AND btrim(ls.s3_url) <> ''

            UNION

            SELECT DISTINCT dm.bucket_name, dm.object_key
            FROM tour_media tm
            JOIN document_metadata dm ON dm.id = tm.document_metadata_id
            WHERE tm.interactions->>'source' = 'LIVESTREAM_VOD'
               OR tm.interactions ? 'livestreamSessionId'
        )
        SELECT bucket_name, object_key FROM livestream_objects
    LOOP
        DELETE FROM storage.objects o
        USING storage.buckets b
        WHERE o.bucket_id = b.id
          AND b.name = rec.bucket_name
          AND o.name = rec.object_key;

        IF FOUND THEN
            storage_deleted := storage_deleted + 1;
            RAISE NOTICE 'Đã xóa Supabase Storage: %/%', rec.bucket_name, rec.object_key;
        ELSE
            storage_missing := storage_missing + 1;
            RAISE NOTICE 'Không có trong Supabase Storage (xóa trên AWS S3): s3://%/%',
                rec.bucket_name, rec.object_key;
        END IF;
    END LOOP;

    RAISE NOTICE 'Supabase Storage: đã xóa % object; cần xóa thủ công trên AWS S3: % object.',
        storage_deleted, storage_missing;
END $$;

COMMIT;


-- =============================================================================
-- PHẦN C — Xác nhận (sau PHẦN B)
-- storage_remaining = 0 hoặc NULL → OK (NULL = bucket nằm trên AWS S3 ngoài Supabase)
-- db_references > 0 → bình thường cho đến khi chạy supabase_remove_livestream.sql
-- =============================================================================

WITH default_bucket AS (
    SELECT COALESCE(
        (
            SELECT dm.bucket_name
            FROM document_metadata dm
            WHERE dm.object_key LIKE 'recordings/%'
            LIMIT 1
        ),
        'ventourkid-dev'
    ) AS bucket_name
),
livestream_objects AS (
    SELECT DISTINCT db.bucket_name, btrim(ls.s3_url) AS object_key
    FROM livestream_sessions ls
    CROSS JOIN default_bucket db
    WHERE ls.s3_url IS NOT NULL AND btrim(ls.s3_url) <> ''

    UNION

    SELECT DISTINCT dm.bucket_name, dm.object_key
    FROM tour_media tm
    JOIN document_metadata dm ON dm.id = tm.document_metadata_id
    WHERE tm.interactions->>'source' = 'LIVESTREAM_VOD'
       OR tm.interactions ? 'livestreamSessionId'
)
SELECT
    (SELECT count(*) FROM livestream_objects) AS db_references,
    CASE
        WHEN to_regclass('storage.objects') IS NULL THEN NULL
        ELSE (
            SELECT count(*)::bigint
            FROM livestream_objects lo
            JOIN storage.buckets b ON b.name = lo.bucket_name
            JOIN storage.objects o ON o.bucket_id = b.id AND o.name = lo.object_key
        )
    END AS storage_remaining;
