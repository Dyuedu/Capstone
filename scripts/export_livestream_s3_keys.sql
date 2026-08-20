-- Xuất storage_key trước khi xóa DB (Supabase hoặc psql)
-- Supabase: dùng scripts/supabase_export_livestream_s3_keys.sql (cùng nội dung bên dưới)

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
