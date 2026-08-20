-- =============================================================================
-- Supabase: gỡ hoàn toàn Livestream khỏi VentourKids
-- Chạy trong SQL Editor (hoặc psql). Idempotent — chạy lại an toàn.
--
-- THỨ Tự BẮT BUỘC:
--   1) Chạy PHẦN A (SELECT) → copy danh sách key
--   2) Chạy scripts/supabase_delete_livestream_s3.sql (xóa file trên storage)
--   3) Chạy PHẦN B (BEGIN…COMMIT) file này
--   4) Restart backend (ddl-auto:none)
--
-- S3 prefix thường gặp: recordings/
-- S3: scripts/supabase_delete_livestream_s3.sql (Supabase SQL Editor)
-- =============================================================================


-- =============================================================================
-- PHẦN A — EXPORT KEY S3 (chạy TRƯỚC khi xóa DB; chỉ đọc)
-- Copy cột "storage_key" sang file rồi xóa trên bucket.
-- =============================================================================

SELECT DISTINCT s3_url AS storage_key, 'livestream_sessions' AS source
FROM livestream_sessions
WHERE s3_url IS NOT NULL AND btrim(s3_url) <> ''

UNION

SELECT DISTINCT dm.object_key AS storage_key, 'tour_media_vod' AS source
FROM tour_media tm
JOIN document_metadata dm ON dm.id = tm.document_metadata_id
WHERE tm.interactions->>'source' = 'LIVESTREAM_VOD'
   OR tm.interactions ? 'livestreamSessionId'

ORDER BY source, storage_key;


-- =============================================================================
-- PHẦN B — DỌN DATABASE (chạy SAU khi đã xóa S3)
-- Bỏ comment BEGIN/COMMIT nếu muốn chạy từng lệnh riêng lẻ.
-- =============================================================================

BEGIN;

-- B.0) Thống kê trước khi xóa (xem tab Results)
SELECT 'livestream_sessions' AS entity, count(*)::bigint AS cnt FROM livestream_sessions
UNION ALL
SELECT 'livestream_session_audiences', count(*) FROM livestream_session_audiences
UNION ALL
SELECT 'operation_plan_items LIVESTREAM', count(*) FROM operation_plan_items WHERE item_kind = 'LIVESTREAM'
UNION ALL
SELECT 'tour_media VOD', count(*) FROM tour_media
  WHERE interactions->>'source' = 'LIVESTREAM_VOD' OR interactions ? 'livestreamSessionId'
UNION ALL
SELECT 'authorization_records LIVESTREAM_ACCESS', count(*) FROM authorization_records WHERE scope = 'LIVESTREAM_ACCESS';


-- B.1) Lưu document_metadata_id của VOD livestream (để dọn metadata sau)
DROP TABLE IF EXISTS _livestream_vod_doc_ids;
CREATE TEMP TABLE _livestream_vod_doc_ids ON COMMIT DROP AS
SELECT DISTINCT tm.document_metadata_id AS id
FROM tour_media tm
WHERE tm.interactions->>'source' = 'LIVESTREAM_VOD'
   OR tm.interactions ? 'livestreamSessionId';


-- B.2) Xóa bài media VOD từ livestream
DELETE FROM tour_media
WHERE interactions->>'source' = 'LIVESTREAM_VOD'
   OR interactions ? 'livestreamSessionId';


-- B.3) Xóa document_metadata chỉ dùng cho VOD vừa gỡ (không còn tour_media tham chiếu)
DELETE FROM document_metadata dm
WHERE dm.id IN (SELECT id FROM _livestream_vod_doc_ids)
  AND NOT EXISTS (SELECT 1 FROM tour_media tm WHERE tm.document_metadata_id = dm.id);


-- B.4) Xóa phiên livestream TRƯỚC operation_plan_items (FK fk_livestream_sessions_plan_item RESTRICT)
-- livestream_session_audiences tự CASCADE khi xóa session
DELETE FROM livestream_sessions;


-- B.5) Xóa item kế hoạch vận hành loại LIVESTREAM
DELETE FROM operation_plan_items WHERE item_kind = 'LIVESTREAM';


-- B.6) RBAC: gỡ LIVESTREAM_VIEW / LIVESTREAM_MANAGE khỏi roles.permissions
UPDATE roles
SET
    permissions = COALESCE(
        (
            SELECT jsonb_agg(to_jsonb(code) ORDER BY code)
            FROM (
                SELECT DISTINCT elem AS code
                FROM jsonb_array_elements_text(COALESCE(permissions, '[]'::jsonb)) AS elem
                WHERE elem NOT IN ('LIVESTREAM_VIEW', 'LIVESTREAM_MANAGE')
            ) filtered
        ),
        '[]'::jsonb
    ),
    updated_at = NOW()
WHERE permissions IS NOT NULL
  AND permissions::text LIKE '%LIVESTREAM_%';


-- B.7) Trip field grants: gỡ capability livestream
UPDATE trip_field_grants
SET capabilities = (
    SELECT COALESCE(jsonb_agg(to_jsonb(cap) ORDER BY cap), '[]'::jsonb)
    FROM (
        SELECT DISTINCT cap
        FROM jsonb_array_elements_text(COALESCE(capabilities, '[]'::jsonb)) AS cap
        WHERE cap NOT IN ('LIVESTREAM_VIEW', 'LIVESTREAM_PUBLISH')
    ) x
)
WHERE capabilities IS NOT NULL
  AND capabilities::text LIKE '%LIVESTREAM_%';


-- B.8) Consent lịch sử (scope đã bỏ khỏi app)
DELETE FROM authorization_records WHERE scope = 'LIVESTREAM_ACCESS';


-- B.9) Chính sách retention livestream
DELETE FROM system_policies WHERE code = 'LIVESTREAM_RECORDINGS';


-- B.10) Thông báo cũ (enum app đã bỏ LIVESTREAM_STARTED)
UPDATE notifications
SET type = 'SYSTEM'
WHERE type = 'LIVESTREAM_STARTED';


-- B.11) Drop bảng livestream (đã rỗng sau B.4; giữ cho idempotent)
DROP TABLE IF EXISTS public.livestream_session_audiences CASCADE;
DROP TABLE IF EXISTS public.livestream_sessions CASCADE;


-- B.12) Xác nhận sau khi xóa
SELECT 'livestream_sessions (should be 0)' AS check_name,
       count(*)::bigint AS remaining
FROM information_schema.tables
WHERE table_schema = 'public' AND table_name = 'livestream_sessions'

UNION ALL

SELECT 'roles with LIVESTREAM permission',
       count(*)::bigint
FROM roles
WHERE permissions::text LIKE '%LIVESTREAM_%'

UNION ALL

SELECT 'operation_plan_items LIVESTREAM',
       count(*)::bigint
FROM operation_plan_items
WHERE item_kind = 'LIVESTREAM';

COMMIT;
