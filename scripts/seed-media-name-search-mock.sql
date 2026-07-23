-- Temporary mock data for testing media search by student name.
-- Test tourId: 90000000-0000-4000-8000-000000000001
-- Test names: "Nguyen An", "Tran Binh", "Le Chi"
--
-- Cleanup when finished:
-- DELETE FROM media_face_matches WHERE media_id IN (
--   '90000000-0000-4000-8000-000000000101',
--   '90000000-0000-4000-8000-000000000102',
--   '90000000-0000-4000-8000-000000000103'
-- );
-- DELETE FROM tour_media WHERE id IN (
--   '90000000-0000-4000-8000-000000000101',
--   '90000000-0000-4000-8000-000000000102',
--   '90000000-0000-4000-8000-000000000103'
-- );
-- DELETE FROM document_metadata WHERE id IN (
--   '90000000-0000-4000-8000-000000000201',
--   '90000000-0000-4000-8000-000000000202',
--   '90000000-0000-4000-8000-000000000203'
-- );

INSERT INTO accounts (
    id,
    phone_number,
    email,
    username,
    password_hash,
    auth_provider,
    full_name,
    status,
    terms_accepted_at,
    terms_version,
    created_at,
    updated_at
)
VALUES (
    '90000000-0000-4000-8000-000000000010',
    '+84900000010',
    'media.mock.parent@ventourkids.local',
    'media.mock.parent',
    '$2a$10$mock.mock.mock.mock.mock.mock.mock.mock.mock.mock.mockmo',
    'LOCAL',
    'Media Mock Parent',
    'ACTIVE',
    NOW(),
    '2026-07',
    NOW(),
    NOW()
)
ON CONFLICT (id) DO UPDATE SET
    full_name = EXCLUDED.full_name,
    status = EXCLUDED.status,
    updated_at = NOW();

INSERT INTO account_roles (account_id, role_id, assigned_at)
SELECT '90000000-0000-4000-8000-000000000010', r.id, NOW()
FROM roles r
WHERE r.code = 'PARENT'
ON CONFLICT (account_id, role_id) DO NOTHING;

INSERT INTO document_metadata (
    id,
    storage_provider,
    bucket_name,
    object_key,
    original_filename,
    mime_type,
    size_bytes,
    checksum_sha256,
    etag,
    visibility,
    created_at
)
VALUES
    (
        '90000000-0000-4000-8000-000000000201',
        'URL',
        'mock-url',
        'https://images.unsplash.com/photo-1502086223501-7ea6ecd79368?auto=format&fit=crop&w=900&q=80',
        'nguyen-an.jpg',
        'image/jpeg',
        1,
        'mock-nguyen-an',
        'mock',
        'PUBLIC',
        NOW()
    ),
    (
        '90000000-0000-4000-8000-000000000202',
        'URL',
        'mock-url',
        'https://images.unsplash.com/photo-1526634332515-d56c5fd16991?auto=format&fit=crop&w=900&q=80',
        'tran-binh.jpg',
        'image/jpeg',
        1,
        'mock-tran-binh',
        'mock',
        'PUBLIC',
        NOW()
    ),
    (
        '90000000-0000-4000-8000-000000000203',
        'URL',
        'mock-url',
        'https://images.unsplash.com/photo-1529156069898-49953e39b3ac?auto=format&fit=crop&w=900&q=80',
        'le-chi.jpg',
        'image/jpeg',
        1,
        'mock-le-chi',
        'mock',
        'PUBLIC',
        NOW()
    )
ON CONFLICT (id) DO UPDATE SET
    storage_provider = EXCLUDED.storage_provider,
    object_key = EXCLUDED.object_key,
    original_filename = EXCLUDED.original_filename,
    visibility = EXCLUDED.visibility;

INSERT INTO tour_media (
    id,
    tour_id,
    uploader_account_id,
    uploader_role,
    document_metadata_id,
    media_type,
    status,
    caption,
    face_processing_status,
    captured_at,
    created_at,
    updated_at
)
VALUES
    (
        '90000000-0000-4000-8000-000000000101',
        '90000000-0000-4000-8000-000000000001',
        '90000000-0000-4000-8000-000000000010',
        'PARENT',
        '90000000-0000-4000-8000-000000000201',
        'IMAGE',
        'APPROVED',
        'Mock photo - Nguyen An',
        'COMPLETED',
        NOW() - INTERVAL '2 hours',
        NOW() - INTERVAL '2 hours',
        NOW()
    ),
    (
        '90000000-0000-4000-8000-000000000102',
        '90000000-0000-4000-8000-000000000001',
        '90000000-0000-4000-8000-000000000010',
        'PARENT',
        '90000000-0000-4000-8000-000000000202',
        'IMAGE',
        'APPROVED',
        'Mock photo - Tran Binh',
        'COMPLETED',
        NOW() - INTERVAL '90 minutes',
        NOW() - INTERVAL '90 minutes',
        NOW()
    ),
    (
        '90000000-0000-4000-8000-000000000103',
        '90000000-0000-4000-8000-000000000001',
        '90000000-0000-4000-8000-000000000010',
        'PARENT',
        '90000000-0000-4000-8000-000000000203',
        'IMAGE',
        'APPROVED',
        'Mock photo - Le Chi',
        'COMPLETED',
        NOW() - INTERVAL '45 minutes',
        NOW() - INTERVAL '45 minutes',
        NOW()
    )
ON CONFLICT (id) DO UPDATE SET
    status = EXCLUDED.status,
    caption = EXCLUDED.caption,
    face_processing_status = EXCLUDED.face_processing_status,
    updated_at = NOW();

INSERT INTO media_face_matches (
    id,
    media_id,
    student_id,
    student_display_name,
    confidence,
    bounding_box,
    provider,
    provider_face_id,
    match_status,
    created_at
)
VALUES
    (
        '90000000-0000-4000-8000-000000000301',
        '90000000-0000-4000-8000-000000000101',
        '90000000-0000-4000-8000-000000000401',
        'Nguyen An',
        0.93000,
        '{"x":120,"y":80,"w":180,"h":180}',
        'MockInsightFace',
        'mock-face-nguyen-an',
        'MATCHED',
        NOW()
    ),
    (
        '90000000-0000-4000-8000-000000000302',
        '90000000-0000-4000-8000-000000000102',
        '90000000-0000-4000-8000-000000000402',
        'Tran Binh',
        0.89000,
        '{"x":96,"y":70,"w":176,"h":176}',
        'MockInsightFace',
        'mock-face-tran-binh',
        'MATCHED',
        NOW()
    ),
    (
        '90000000-0000-4000-8000-000000000303',
        '90000000-0000-4000-8000-000000000103',
        '90000000-0000-4000-8000-000000000403',
        'Le Chi',
        0.86000,
        '{"x":108,"y":72,"w":168,"h":168}',
        'MockInsightFace',
        'mock-face-le-chi',
        'MATCHED',
        NOW()
    )
ON CONFLICT (id) DO UPDATE SET
    student_display_name = EXCLUDED.student_display_name,
    confidence = EXCLUDED.confidence,
    match_status = EXCLUDED.match_status;
