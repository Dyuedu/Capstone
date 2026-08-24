-- =============================================================================
-- Supabase: dọn ATTENDANCE ALIGHTING/HEADCOUNT neo ngoài DROPOFF
-- Chạy trong SQL Editor. Idempotent.
--
-- Bối cảnh: seed mới chỉ tạo "Kiểm soát sĩ số xuống xe" tại DROPOFF.
-- Plan cũ vẫn có ALIGHTING ở mỗi địa điểm mới — script này xóa các item thừa
-- CHỈ KHI chưa có attendance_sessions gắn (an toàn runtime).
-- =============================================================================


-- PHẦN A — Preview (chỉ đọc)
SELECT
    i.id AS plan_item_id,
    i.operation_plan_id,
    i.title,
    i.anchor_checkpoint_id,
    oc.kind AS checkpoint_kind,
    oc.name AS checkpoint_name,
    EXISTS (
        SELECT 1
        FROM attendance_sessions s
        WHERE s.operation_plan_item_id = i.id
    ) AS has_session
FROM operation_plan_items i
JOIN operation_checkpoints oc ON oc.id = i.anchor_checkpoint_id
WHERE i.item_kind = 'ATTENDANCE'
  AND i.attendance_config->>'legType' = 'ALIGHTING'
  AND UPPER(TRIM(oc.kind)) <> 'DROPOFF'
ORDER BY i.operation_plan_id, i.sort_order;


-- PHẦN B — Xóa item chưa có session (an toàn)
BEGIN;

WITH deletable AS (
    SELECT i.id
    FROM operation_plan_items i
    JOIN operation_checkpoints oc ON oc.id = i.anchor_checkpoint_id
    WHERE i.item_kind = 'ATTENDANCE'
      AND i.attendance_config->>'legType' = 'ALIGHTING'
      AND UPPER(TRIM(oc.kind)) <> 'DROPOFF'
      AND NOT EXISTS (
          SELECT 1
          FROM attendance_sessions s
          WHERE s.operation_plan_item_id = i.id
      )
)
DELETE FROM operation_plan_items i
WHERE i.id IN (SELECT id FROM deletable);

-- PHẦN C — Cảnh báo item còn lại (đã có session — không xóa)
SELECT
    i.id AS plan_item_id,
    i.operation_plan_id,
    i.title,
    oc.kind AS checkpoint_kind,
    oc.name AS checkpoint_name,
    count(s.id) AS session_count
FROM operation_plan_items i
JOIN operation_checkpoints oc ON oc.id = i.anchor_checkpoint_id
JOIN attendance_sessions s ON s.operation_plan_item_id = i.id
WHERE i.item_kind = 'ATTENDANCE'
  AND i.attendance_config->>'legType' = 'ALIGHTING'
  AND UPPER(TRIM(oc.kind)) <> 'DROPOFF'
GROUP BY i.id, i.operation_plan_id, i.title, oc.kind, oc.name
ORDER BY i.operation_plan_id;

COMMIT;
