-- =====================================================================
-- CHẨN ĐOÁN vì sao điểm danh / media KHÔNG bắt được khuôn mặt tester
-- Chạy trên DB thật (psql). Định danh tester theo tên plaintext trong roster.
-- Đọc kết quả theo hướng dẫn ở cuối file.
-- =====================================================================

-- (0) Tìm roster student của tester + school + operation plan
WITH tester AS (
  SELECT brs.id AS roster_student_id, brs.school_id, brs.operation_plan_id, brs.roster_status
  FROM public.booking_roster_students brs
  WHERE brs.full_name_encrypted = 'Học Sinh Test (BẠN)'
)
SELECT * FROM tester;

-- (1) Các face_embedding của tester: có ACTIVE + is_primary không? dimension?
--     (chỉ dùng cột chắc chắn tồn tại: id, is_primary, status, quality_score, embedding)
SELECT fe.id, fe.is_primary, fe.status, fe.quality_score,
       extensions.vector_dims(fe.embedding) AS dims,
       -- sanity: embedding có bị "phẳng" (mọi chiều gần bằng nhau) hay không
       left(fe.embedding::text, 60) AS embedding_head
FROM public.face_embedding fe
JOIN public.booking_roster_students brs ON brs.id = fe.roster_student_id
WHERE brs.full_name_encrypted = 'Học Sinh Test (BẠN)'
ORDER BY fe.is_primary DESC, fe.created_at DESC;

-- (2) Tester có còn nằm trong danh sách "cần enroll" không? (kỳ vọng: KHÔNG có dòng nào)
SELECT brs.id, brs.full_name_encrypted
FROM public.booking_roster_students brs
WHERE brs.full_name_encrypted = 'Học Sinh Test (BẠN)'
  AND brs.roster_status = 'ACTIVE'
  AND NOT EXISTS (
    SELECT 1 FROM public.face_embedding fe
    WHERE fe.roster_student_id = brs.id AND fe.status = 'ACTIVE' AND fe.is_primary = true);

-- (3) MÔ PHỎNG search điểm danh: lấy embedding primary của tester làm "query"
--     và tìm 5 người gần nhất trong TRƯỜNG. Kỳ vọng: tester đứng đầu, confidence ~1.0.
--     Nếu tester KHÔNG đứng đầu, hoặc confidence tester < 0.72 -> matching infra/embedding có vấn đề.
WITH q AS (
  SELECT fe.embedding AS emb
  FROM public.face_embedding fe
  JOIN public.booking_roster_students brs ON brs.id = fe.roster_student_id
  WHERE brs.full_name_encrypted = 'Học Sinh Test (BẠN)'
    AND fe.status = 'ACTIVE' AND fe.is_primary = true
  LIMIT 1
),
sch AS (
  SELECT school_id FROM public.booking_roster_students
  WHERE full_name_encrypted = 'Học Sinh Test (BẠN)' LIMIT 1
)
SELECT brs.full_name_encrypted,
       fe.is_primary,
       (1 - (fe.embedding OPERATOR(extensions.<=>) q.emb))::numeric(6,4) AS confidence
FROM public.face_embedding fe
JOIN public.booking_roster_students brs ON brs.id = fe.roster_student_id
CROSS JOIN q
WHERE brs.school_id = (SELECT school_id FROM sch)
  AND brs.roster_status = 'ACTIVE'
  AND fe.status = 'ACTIVE' AND fe.is_primary = true
ORDER BY fe.embedding OPERATOR(extensions.<=>) q.emb
LIMIT 5;

-- (4) Nếu điểm danh riêng lỗi (media OK): kiểm tra session điểm danh có gắn xe không,
--     và tester có nằm trong operation_vehicle_rosters của xe đó không (gate OUT_OF_VEHICLE).
SELECT s.id AS session_id, s.status, s.operation_vehicle_id,
       EXISTS (
         SELECT 1 FROM public.operation_vehicle_rosters ovr
         JOIN public.booking_roster_students brs ON brs.id = ovr.roster_student_id
         WHERE ovr.operation_plan_id = s.tour_id
           AND ovr.operation_vehicle_id = s.operation_vehicle_id
           AND ovr.active = true
           AND brs.full_name_encrypted = 'Học Sinh Test (BẠN)'
       ) AS tester_on_session_vehicle
FROM public.attendance_sessions s
WHERE s.status = 'OPEN'
ORDER BY s.created_at DESC
LIMIT 5;

-- (5) *** QUAN TRỌNG NHẤT khi (1)&(3) đã OK ***
--     Kết quả các lần QUÉT LIVE gần đây (điểm danh). Backend ghi vào audit_logs domain=FACE_MATCH.
--     Cho biết confidence THỰC TẾ mà embedding app gửi lên đạt được.
--     => Quét thử 1 lần (điểm danh mặt bạn) RỒI chạy query này.
SELECT al.created_at,
       al.to_status                         AS result,
       al.payload->>'confidence'            AS confidence,
       al.payload->>'matchedRosterStudentId' AS matched_student,
       al.payload->>'attendanceSessionId'   AS session_id
FROM public.audit_logs al
WHERE al.domain = 'FACE_MATCH'
ORDER BY al.created_at DESC
LIMIT 20;

-- =====================================================================
-- ĐỌC KẾT QUẢ:
-- (5) result='MATCHED'                      -> match OK ở backend (lỗi khác: ghi record / UI).
--     result='NOT_MATCHED' + confidence thấp -> embedding LIVE app gửi KHÔNG khớp mặt đã lưu
--                                               (app dùng model/khác chuẩn hoá khác lúc enroll).
--     result='NOT_MATCHED' + confidence rỗng/không có candidate -> app KHÔNG gửi embedding
--                                               (hoặc gửi rỗng) -> lỗi phía app, chưa gọi tới match.
--     KHÔNG có dòng nào               -> app CHƯA hề gọi endpoint điểm danh khuôn mặt (lỗi phía app).
-- (1) Nếu KHÔNG có dòng is_primary=true / status=ACTIVE  -> enroll chưa lưu primary embedding (lỗi enroll).
--     Nếu dims <> 512 -> sai model/dimension.
--     Nếu embedding_head kiểu "[0.0441...,0.0441...]" lặp lại 1 số -> đây là VECTOR GIẢ của seed, không phải mặt thật.
-- (3) Nếu tester đứng đầu với confidence ~1.0 -> hạ tầng pgvector + embedding lưu ĐỀU ỔN
--        => lỗi nằm ở embedding LIVE lúc quét (provider trả khác lúc enroll, hoặc app gửi embedding rỗng).
--     Nếu confidence tester thấp/không đứng đầu -> embedding tester lưu bị hỏng.
-- (4) tester_on_session_vehicle = false -> điểm danh bị chặn OUT_OF_VEHICLE (session gắn sai xe).
-- =====================================================================
