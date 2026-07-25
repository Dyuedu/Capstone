-- ============================================================
-- SCRIPT: Ghép 4 S3 key vào 4 session ENDED mới nhất
-- Chạy STEP 1 trước để verify, sau đó mới chạy STEP 2
-- ============================================================

-- ────────────────────────────────────────────────────────────
-- STEP 1: Kiểm tra 4 session sẽ được update (chỉ SELECT)
-- Đọc kết quả → đối chiếu started_at / ended_at với timestamps
-- ────────────────────────────────────────────────────────────
SELECT
    ROW_NUMBER() OVER (ORDER BY ended_at DESC) AS row_num,
    id,
    TO_CHAR(started_at AT TIME ZONE 'Asia/Ho_Chi_Minh', 'DD/MM HH24:MI') AS started_at_ict,
    TO_CHAR(ended_at   AT TIME ZONE 'Asia/Ho_Chi_Minh', 'DD/MM HH24:MI') AS ended_at_ict,
    egress_id,
    s3_url
FROM livestream_sessions
WHERE status = 'ENDED'
  AND s3_url IS NULL
ORDER BY ended_at DESC
LIMIT 4;

-- Kết quả mong đợi sau STEP 1:
-- row_num=1 → session kết thúc muộn nhất  → sẽ gán 1782557242.mp4
-- row_num=2 → session kết thúc thứ 2       → sẽ gán 1782552316.mp4
-- row_num=3 → session kết thúc thứ 3       → sẽ gán 1782550380.mp4
-- row_num=4 → session kết thúc sớm nhất   → sẽ gán 1782550347.mp4

-- ────────────────────────────────────────────────────────────
-- STEP 2: UPDATE (chỉ chạy sau khi đã verify STEP 1 đúng)
-- ────────────────────────────────────────────────────────────
WITH ranked AS (
    SELECT
        id,
        ROW_NUMBER() OVER (ORDER BY ended_at DESC) AS rn
    FROM livestream_sessions
    WHERE status = 'ENDED'
      AND s3_url IS NULL
    ORDER BY ended_at DESC
    LIMIT 4
)
UPDATE livestream_sessions
SET s3_url = CASE
    WHEN id = (SELECT id FROM ranked WHERE rn = 1)
        THEN 'recordings/00000000-0000-0000-0000-000000000000/1782557242.mp4'
    WHEN id = (SELECT id FROM ranked WHERE rn = 2)
        THEN 'recordings/00000000-0000-0000-0000-000000000000/1782552316.mp4'
    WHEN id = (SELECT id FROM ranked WHERE rn = 3)
        THEN 'recordings/00000000-0000-0000-0000-000000000000/1782550380.mp4'
    WHEN id = (SELECT id FROM ranked WHERE rn = 4)
        THEN 'recordings/00000000-0000-0000-0000-000000000000/1782550347.mp4'
END,
updated_at = NOW()
WHERE id IN (SELECT id FROM ranked);

-- ────────────────────────────────────────────────────────────
-- STEP 3: Verify sau khi UPDATE
-- ────────────────────────────────────────────────────────────
SELECT
    id,
    TO_CHAR(ended_at AT TIME ZONE 'Asia/Ho_Chi_Minh', 'DD/MM HH24:MI') AS ended_at_ict,
    s3_url,
    CASE WHEN s3_url IS NOT NULL THEN '✅ hasRecording=true' ELSE '❌ NULL' END AS replay_status
FROM livestream_sessions
WHERE status = 'ENDED'
  AND s3_url IS NOT NULL
ORDER BY ended_at DESC
LIMIT 4;
