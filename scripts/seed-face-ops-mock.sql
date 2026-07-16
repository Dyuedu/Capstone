BEGIN;

CREATE SCHEMA IF NOT EXISTS parent;

ALTER TABLE schools ADD COLUMN IF NOT EXISTS school_code VARCHAR(64);
ALTER TABLE elasticsearch_sync_outbox ADD COLUMN IF NOT EXISTS processed_at TIMESTAMP WITHOUT TIME ZONE;
CREATE UNIQUE INDEX IF NOT EXISTS uq_schools_school_code
    ON schools (school_code)
    WHERE school_code IS NOT NULL;

CREATE TABLE IF NOT EXISTS students (
    id UUID PRIMARY KEY,
    school_id UUID NOT NULL REFERENCES schools(id),
    student_code VARCHAR(64),
    full_name VARCHAR(160) NOT NULL,
    date_of_birth DATE,
    gender VARCHAR(20),
    parent_name VARCHAR(160),
    parent_phone_encrypted VARCHAR(255),
    parent_phone_masked VARCHAR(32),
    identity_hash VARCHAR(128) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now()
);

CREATE UNIQUE INDEX IF NOT EXISTS uq_students_school_code
    ON students (school_id, student_code)
    WHERE student_code IS NOT NULL;

CREATE TABLE IF NOT EXISTS school_classes (
    id UUID PRIMARY KEY,
    school_id UUID NOT NULL REFERENCES schools(id),
    academic_year VARCHAR(20) NOT NULL,
    class_name VARCHAR(100) NOT NULL,
    normalized_class_name VARCHAR(100) NOT NULL,
    student_count INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS student_class_memberships (
    id UUID PRIMARY KEY,
    school_id UUID NOT NULL REFERENCES schools(id),
    student_id UUID NOT NULL REFERENCES students(id),
    class_id UUID NOT NULL REFERENCES school_classes(id),
    academic_year VARCHAR(20) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now()
);

ALTER TABLE booking_roster_students ADD COLUMN IF NOT EXISTS student_id UUID;
ALTER TABLE booking_roster_students ADD COLUMN IF NOT EXISTS class_id UUID;
ALTER TABLE booking_roster_students ADD COLUMN IF NOT EXISTS parent_phone_hash VARCHAR(128);
ALTER TABLE booking_roster_students ADD COLUMN IF NOT EXISTS identity_number_hash VARCHAR(128);
ALTER TABLE booking_roster_students ADD COLUMN IF NOT EXISTS fallback_key_hash VARCHAR(128);
CREATE UNIQUE INDEX IF NOT EXISTS uq_booking_roster_student_compat
    ON booking_roster_students (operation_plan_id, student_id)
    WHERE student_id IS NOT NULL;

CREATE TABLE IF NOT EXISTS attendance_sessions (
    id UUID PRIMARY KEY,
    tour_id UUID NOT NULL,
    school_id UUID,
    checkpoint_id UUID,
    session_type VARCHAR(30) NOT NULL DEFAULT 'FACE',
    status VARCHAR(30) NOT NULL DEFAULT 'OPEN',
    started_by UUID NOT NULL REFERENCES accounts(id),
    closed_by UUID REFERENCES accounts(id),
    started_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(),
    closed_at TIMESTAMP WITH TIME ZONE,
    summary JSONB,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(),
    CONSTRAINT ck_attendance_sessions_type CHECK (session_type IN ('FACE', 'MANUAL', 'MIXED')),
    CONSTRAINT ck_attendance_sessions_status CHECK (status IN ('OPEN', 'CLOSED', 'CANCELLED'))
);

CREATE TABLE IF NOT EXISTS attendance_records (
    id UUID PRIMARY KEY,
    session_id UUID NOT NULL REFERENCES attendance_sessions(id) ON DELETE CASCADE,
    roster_student_id UUID NOT NULL REFERENCES booking_roster_students(id),
    final_status VARCHAR(30) NOT NULL DEFAULT 'PENDING',
    method VARCHAR(40) NOT NULL DEFAULT 'MANUAL_REQUIRED',
    confidence NUMERIC(8, 6),
    source_match_log_id UUID,
    override_reason TEXT,
    overridden_by UUID REFERENCES accounts(id),
    overridden_at TIMESTAMP WITH TIME ZONE,
    recorded_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(),
    CONSTRAINT uq_attendance_records_session_roster_student UNIQUE (session_id, roster_student_id),
    CONSTRAINT ck_attendance_records_status CHECK (final_status IN ('PENDING', 'PRESENT', 'ABSENT', 'LATE')),
    CONSTRAINT ck_attendance_records_method CHECK (method IN ('FACE_RECOGNITION', 'LOW_CONFIDENCE', 'NOT_MATCHED', 'MANUAL_REQUIRED', 'MANUAL_OVERRIDE', 'OFFLINE_SYNC'))
);

CREATE TABLE IF NOT EXISTS attendance_audit_events (
    id UUID PRIMARY KEY,
    session_id UUID NOT NULL REFERENCES attendance_sessions(id) ON DELETE CASCADE,
    roster_student_id UUID REFERENCES booking_roster_students(id),
    actor_id UUID REFERENCES accounts(id),
    action VARCHAR(80) NOT NULL,
    reason TEXT,
    payload JSONB,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS parent.parent_child_links (
    id UUID PRIMARY KEY,
    parent_user_id UUID NOT NULL REFERENCES accounts(id),
    student_id UUID NOT NULL REFERENCES students(id),
    school_id UUID NOT NULL REFERENCES schools(id),
    link_status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE',
    linked_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(),
    revoked_at TIMESTAMP WITH TIME ZONE,
    revoked_reason TEXT,
    verified_by_system BOOLEAN NOT NULL DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(),
    CONSTRAINT uq_parent_student UNIQUE (parent_user_id, student_id),
    CONSTRAINT ck_parent_child_link_status CHECK (link_status IN ('ACTIVE', 'REVOKED', 'SUSPENDED', 'PENDING'))
);

CREATE TABLE IF NOT EXISTS parent.child_consents (
    id UUID PRIMARY KEY,
    student_id UUID NOT NULL REFERENCES students(id),
    school_id UUID NOT NULL REFERENCES schools(id),
    consent_type VARCHAR(40) NOT NULL,
    status VARCHAR(30) NOT NULL DEFAULT 'PENDING',
    confirmed_by UUID REFERENCES accounts(id),
    revoked_by UUID REFERENCES accounts(id),
    revoked_reason TEXT,
    confirmed_at TIMESTAMP WITH TIME ZONE,
    revoked_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(),
    CONSTRAINT uq_child_consent_type UNIQUE (student_id, consent_type),
    CONSTRAINT ck_child_consent_type CHECK (consent_type IN ('FACE_ATTENDANCE', 'MEDIA_AND_LIVESTREAM', 'INDIVIDUAL_TRACKER')),
    CONSTRAINT ck_child_consent_status CHECK (status IN ('GRANTED', 'PENDING', 'REVOKED', 'NOT_APPLICABLE'))
);

CREATE TABLE IF NOT EXISTS parent.face_sample_submissions (
    id UUID PRIMARY KEY,
    parent_user_id UUID NOT NULL REFERENCES accounts(id),
    student_id UUID NOT NULL REFERENCES students(id),
    image_url TEXT NOT NULL,
    captured_at TIMESTAMP WITH TIME ZONE,
    status VARCHAR(30) NOT NULL DEFAULT 'ENROLLING',
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(),
    CONSTRAINT ck_parent_face_submission_status CHECK (status IN ('ENROLLING', 'APPROVED', 'REJECTED'))
);

CREATE TABLE IF NOT EXISTS parent.audit_events (
    id UUID PRIMARY KEY,
    parent_user_id UUID REFERENCES accounts(id),
    student_id UUID REFERENCES students(id),
    action VARCHAR(80) NOT NULL,
    reason TEXT,
    payload JSONB,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_attendance_sessions_tour ON attendance_sessions (tour_id, status, started_at DESC);
CREATE INDEX IF NOT EXISTS idx_attendance_records_session_status ON attendance_records (session_id, final_status);
CREATE INDEX IF NOT EXISTS idx_parent_child_parent ON parent.parent_child_links (parent_user_id, link_status);
CREATE INDEX IF NOT EXISTS idx_parent_child_student ON parent.parent_child_links (student_id, link_status);
CREATE INDEX IF NOT EXISTS idx_child_consents_student ON parent.child_consents (student_id, consent_type, status);

INSERT INTO accounts (id, email, phone_number, username, password_hash, full_name, status, auth_provider, created_at, updated_at)
VALUES
    ('00000000-0000-4000-8000-00000000a001', 'mock.teacher@ventour.test', '+84909999001', 'mock.teacher', '$2a$10$7kaZU9ryVhBulPfgIk1YDeXUEZq9/dz33KtpsyWd24lB4/GpzIPym', 'Mock Teacher', 'ACTIVE', 'LOCAL', now(), now()),
    ('00000000-0000-4000-8000-00000000a002', 'mock.parent@ventour.test', '+84909999002', 'mock.parent', '$2a$10$7kaZU9ryVhBulPfgIk1YDeXUEZq9/dz33KtpsyWd24lB4/GpzIPym', 'Mock Parent', 'ACTIVE', 'LOCAL', now(), now()),
    ('00000000-0000-4000-8000-00000000a003', 'mock.guide@ventour.test', '+84909999003', 'mock.guide', '$2a$10$7kaZU9ryVhBulPfgIk1YDeXUEZq9/dz33KtpsyWd24lB4/GpzIPym', 'Mock Tour Guide', 'ACTIVE', 'LOCAL', now(), now()),
    ('00000000-0000-4000-8000-00000000a004', 'mock.schoolrep@ventour.test', '+84909999004', 'mock.schoolrep', '$2a$10$7kaZU9ryVhBulPfgIk1YDeXUEZq9/dz33KtpsyWd24lB4/GpzIPym', 'Mock School Rep', 'ACTIVE', 'LOCAL', now(), now()),
    ('00000000-0000-4000-8000-00000000a005', 'mock.admin@ventour.test', '+84909999005', 'mock.admin', '$2a$10$7kaZU9ryVhBulPfgIk1YDeXUEZq9/dz33KtpsyWd24lB4/GpzIPym', 'Mock Admin', 'ACTIVE', 'LOCAL', now(), now()),
    ('27281913-9f97-4a5e-8b37-af036422f02b', 'unichim1@gmail.com', '+84908888111', 'unichim1', '$2a$10$7kaZU9ryVhBulPfgIk1YDeXUEZq9/dz33KtpsyWd24lB4/GpzIPym', 'Uni Chim Parent', 'ACTIVE', 'LOCAL', now(), now())
ON CONFLICT (id) DO UPDATE SET
    password_hash = EXCLUDED.password_hash,
    status = 'ACTIVE',
    updated_at = now();

INSERT INTO account_roles (account_id, role_id, assigned_at)
SELECT v.account_id, r.id, now()
FROM (VALUES
    ('00000000-0000-4000-8000-00000000a001'::uuid, 'TEACHER'),
    ('00000000-0000-4000-8000-00000000a002'::uuid, 'PARENT'),
    ('00000000-0000-4000-8000-00000000a003'::uuid, 'TOUR_GUIDE'),
    ('00000000-0000-4000-8000-00000000a004'::uuid, 'SCHOOL_REPRESENTATIVE'),
    ('00000000-0000-4000-8000-00000000a005'::uuid, 'ADMIN'),
    ('27281913-9f97-4a5e-8b37-af036422f02b'::uuid, 'PARENT')
) AS v(account_id, role_code)
JOIN roles r ON r.code = v.role_code
ON CONFLICT DO NOTHING;

INSERT INTO parent_profiles (id, account_id, created_at, updated_at)
VALUES
    ('00000000-0000-4000-8000-00000000a201', '00000000-0000-4000-8000-00000000a002', now(), now()),
    ('00000000-0000-4000-8000-00000000a202', '27281913-9f97-4a5e-8b37-af036422f02b', now(), now())
ON CONFLICT (account_id) DO UPDATE SET updated_at = now();

INSERT INTO schools (id, name, address_line, phone, email, website_url, status, school_code, created_at, updated_at)
VALUES (
    '00000000-0000-4000-8000-00000000f001',
    'Mock Primary School',
    '123 Mock Street, District Test',
    '+84901234567',
    'school.mock@ventour.test',
    'https://mock-school.ventour.test',
    'ACTIVE',
    'MOCK-SCHOOL',
    now(),
    now()
)
ON CONFLICT (id) DO UPDATE SET
    name = EXCLUDED.name,
    school_code = EXCLUDED.school_code,
    status = 'ACTIVE',
    updated_at = now();

INSERT INTO school_representative_profiles (id, account_id, school_id, full_name, position_title, department, contact_email, contact_phone, participation_reason, created_at, updated_at)
VALUES (
    '00000000-0000-4000-8000-00000000a104',
    '00000000-0000-4000-8000-00000000a004',
    '00000000-0000-4000-8000-00000000f001',
    'Mock School Representative',
    'QA Representative',
    'Testing',
    'mock.schoolrep@ventour.test',
    '+84909999004',
    'Mock data for face ops testing',
    now(),
    now()
)
ON CONFLICT (id) DO UPDATE SET updated_at = now();

INSERT INTO school_classes (id, school_id, academic_year, class_name, normalized_class_name, student_count, created_at, updated_at)
VALUES (
    '00000000-0000-4000-8000-00000000c001',
    '00000000-0000-4000-8000-00000000f001',
    '2026-2027',
    'MOCK-3A',
    'mock-3a',
    10,
    now(),
    now()
)
ON CONFLICT (id) DO UPDATE SET student_count = 10, updated_at = now();

WITH mock_students(ord, code, full_name, dob, gender, parent_name) AS (
    VALUES
        (1, 'MOCK-STU-001', 'Nguyen Van An',    '2018-01-11'::date, 'MALE',   'Mock Parent 01'),
        (2, 'MOCK-STU-002', 'Tran Thi Binh',   '2018-02-12'::date, 'FEMALE', 'Mock Parent 02'),
        (3, 'MOCK-STU-003', 'Le Minh Chau',    '2018-03-13'::date, 'FEMALE', 'Mock Parent 03'),
        (4, 'MOCK-STU-004', 'Pham Gia Dung',   '2018-04-14'::date, 'MALE',   'Mock Parent 04'),
        (5, 'MOCK-STU-005', 'Hoang Bao Han',   '2018-05-15'::date, 'FEMALE', 'Mock Parent 05'),
        (6, 'MOCK-STU-006', 'Do Quang Huy',    '2018-06-16'::date, 'MALE',   'Mock Parent 06'),
        (7, 'MOCK-STU-007', 'Bui Ngoc Linh',   '2018-07-17'::date, 'FEMALE', 'Mock Parent 07'),
        (8, 'MOCK-STU-008', 'Dang Tuan Minh',  '2018-08-18'::date, 'MALE',   'Mock Parent 08'),
        (9, 'MOCK-STU-009', 'Vu Ha My',        '2018-09-19'::date, 'FEMALE', 'Mock Parent 09'),
        (10,'MOCK-STU-010', 'Phan Duc Nam',    '2018-10-20'::date, 'MALE',   'Mock Parent 10')
)
INSERT INTO students (id, school_id, student_code, full_name, date_of_birth, gender, parent_name, parent_phone_masked, identity_hash, created_at, updated_at)
SELECT
    ('00000000-0000-4000-8000-000000001' || lpad(ord::text, 3, '0'))::uuid,
    '00000000-0000-4000-8000-00000000f001'::uuid,
    code,
    full_name,
    dob,
    gender,
    parent_name,
    '+8490***' || lpad(ord::text, 3, '0'),
    md5('MOCK-SCHOOL:' || code),
    now(),
    now()
FROM mock_students
ON CONFLICT (id) DO UPDATE SET
    student_code = EXCLUDED.student_code,
    full_name = EXCLUDED.full_name,
    date_of_birth = EXCLUDED.date_of_birth,
    gender = EXCLUDED.gender,
    updated_at = now();

WITH mock_students(ord) AS (SELECT generate_series(1, 10))
INSERT INTO student_class_memberships (id, school_id, student_id, class_id, academic_year, created_at, updated_at)
SELECT
    ('00000000-0000-4000-8000-000000002' || lpad(ord::text, 3, '0'))::uuid,
    '00000000-0000-4000-8000-00000000f001'::uuid,
    ('00000000-0000-4000-8000-000000001' || lpad(ord::text, 3, '0'))::uuid,
    '00000000-0000-4000-8000-00000000c001'::uuid,
    '2026-2027',
    now(),
    now()
FROM mock_students
ON CONFLICT (id) DO UPDATE SET updated_at = now();

INSERT INTO tour_packages (id, name, description, base_price, duration_days, min_capacity, max_capacity, target_grade, status, created_by_staff_profile_id, created_at, updated_at)
VALUES (
    '00000000-0000-4000-8000-00000000d001',
    'Mock Museum Discovery Tour',
    'Mock package for face attendance and media search testing',
    250000,
    1,
    5,
    40,
    'Grade 3',
    'PUBLISHED',
    '00000000-0000-4000-8000-00000000a001',
    now(),
    now()
)
ON CONFLICT (id) DO UPDATE SET updated_at = now();

INSERT INTO tour_packages (id, name, description, base_price, duration_days, min_capacity, max_capacity, target_grade, status, created_by_staff_profile_id, created_at, updated_at)
VALUES (
    '00000000-0000-4000-8000-00000000d002',
    'Mock Zoo Science Activity',
    'Pending mock activity for parent trip-link testing',
    280000,
    1,
    1,
    40,
    'Grade 3',
    'PUBLISHED',
    '00000000-0000-4000-8000-00000000a001',
    now(),
    now()
)
ON CONFLICT (id) DO UPDATE SET
    name = EXCLUDED.name,
    description = EXCLUDED.description,
    status = 'PUBLISHED',
    updated_at = now();

INSERT INTO bookings (id, status, desired_tour_date, expected_student_count, school_representative_profile_id, special_requirements, target_grade, tour_package_id, version, created_at, updated_at)
VALUES (
    '00000000-0000-4000-8000-00000000b001',
    'CONFIRMED',
    current_date,
    10,
    '00000000-0000-4000-8000-00000000a104',
    'Mock booking for face ops QA',
    'MOCK-3A',
    '00000000-0000-4000-8000-00000000d001',
    1,
    now(),
    now()
)
ON CONFLICT (id) DO UPDATE SET
    status = 'CONFIRMED',
    desired_tour_date = current_date,
    expected_student_count = 10,
    updated_at = now();

INSERT INTO bookings (id, status, desired_tour_date, expected_student_count, school_representative_profile_id, special_requirements, target_grade, tour_package_id, version, created_at, updated_at)
VALUES (
    '00000000-0000-4000-8000-00000000b002',
    'CONFIRMED',
    current_date + interval '1 day',
    1,
    '00000000-0000-4000-8000-00000000a104',
    'Pending mock booking for parent link QA',
    'MOCK-3A',
    '00000000-0000-4000-8000-00000000d002',
    1,
    now(),
    now()
)
ON CONFLICT (id) DO UPDATE SET
    status = 'CONFIRMED',
    desired_tour_date = current_date + interval '1 day',
    expected_student_count = 1,
    tour_package_id = EXCLUDED.tour_package_id,
    updated_at = now();

INSERT INTO operation_plans (id, booking_id, status, created_at, updated_at)
VALUES (
    '00000000-0000-4000-8000-00000000b001',
    '00000000-0000-4000-8000-00000000b001',
    'LOCKED',
    now(),
    now()
)
ON CONFLICT (id) DO UPDATE SET
    status = 'LOCKED',
    updated_at = now();

INSERT INTO operation_plans (id, booking_id, status, created_at, updated_at)
VALUES (
    '00000000-0000-4000-8000-00000000b002',
    '00000000-0000-4000-8000-00000000b002',
    'LOCKED',
    now(),
    now()
)
ON CONFLICT (id) DO UPDATE SET
    status = 'LOCKED',
    updated_at = now();

INSERT INTO roster_import_batches (id, booking_id, school_id, uploaded_by_account_id, file_name, file_hash, status, total_rows, success_rows, failed_rows, retention_expires_at, started_at, completed_at)
VALUES (
    '00000000-0000-4000-8000-00000000e001',
    '00000000-0000-4000-8000-00000000b001',
    '00000000-0000-4000-8000-00000000f001',
    '00000000-0000-4000-8000-00000000a004',
    'mock-face-ops-roster.csv',
    md5('mock-face-ops-roster'),
    'SUCCESS',
    10,
    10,
    0,
    now() + interval '1 year',
    now(),
    now()
)
ON CONFLICT (id) DO UPDATE SET completed_at = now();

INSERT INTO roster_import_batches (id, booking_id, school_id, uploaded_by_account_id, file_name, file_hash, status, total_rows, success_rows, failed_rows, retention_expires_at, started_at, completed_at)
VALUES (
    '00000000-0000-4000-8000-00000000e002',
    '00000000-0000-4000-8000-00000000b002',
    '00000000-0000-4000-8000-00000000f001',
    '00000000-0000-4000-8000-00000000a004',
    'mock-pending-parent-link-roster.csv',
    md5('mock-pending-parent-link-roster'),
    'SUCCESS',
    1,
    1,
    0,
    now() + interval '1 year',
    now(),
    now()
)
ON CONFLICT (id) DO UPDATE SET completed_at = now();

WITH mock_students(ord, code, full_name, dob, gender, parent_name) AS (
    VALUES
        (1, 'MOCK-STU-001', 'Nguyen Van An',    '2018-01-11', 'MALE',   'Mock Parent 01'),
        (2, 'MOCK-STU-002', 'Tran Thi Binh',   '2018-02-12', 'FEMALE', 'Mock Parent 02'),
        (3, 'MOCK-STU-003', 'Le Minh Chau',    '2018-03-13', 'FEMALE', 'Mock Parent 03'),
        (4, 'MOCK-STU-004', 'Pham Gia Dung',   '2018-04-14', 'MALE',   'Mock Parent 04'),
        (5, 'MOCK-STU-005', 'Hoang Bao Han',   '2018-05-15', 'FEMALE', 'Mock Parent 05'),
        (6, 'MOCK-STU-006', 'Do Quang Huy',    '2018-06-16', 'MALE',   'Mock Parent 06'),
        (7, 'MOCK-STU-007', 'Bui Ngoc Linh',   '2018-07-17', 'FEMALE', 'Mock Parent 07'),
        (8, 'MOCK-STU-008', 'Dang Tuan Minh',  '2018-08-18', 'MALE',   'Mock Parent 08'),
        (9, 'MOCK-STU-009', 'Vu Ha My',        '2018-09-19', 'FEMALE', 'Mock Parent 09'),
        (10,'MOCK-STU-010', 'Phan Duc Nam',    '2018-10-20', 'MALE',   'Mock Parent 10')
)
INSERT INTO booking_roster_students (
    id, operation_plan_id, school_id, student_id, class_id, import_batch_id, row_number,
    full_name_encrypted, full_name_masked, date_of_birth_encrypted, gender,
    student_code_hash, roster_identity_hash, class_name, normalized_class_name,
    parent_name_encrypted, parent_phone_masked, retention_expires_at, created_at, updated_at
)
SELECT
    ('00000000-0000-4000-8000-000000003' || lpad(ord::text, 3, '0'))::uuid,
    '00000000-0000-4000-8000-00000000b001'::uuid,
    '00000000-0000-4000-8000-00000000f001'::uuid,
    ('00000000-0000-4000-8000-000000001' || lpad(ord::text, 3, '0'))::uuid,
    '00000000-0000-4000-8000-00000000c001'::uuid,
    '00000000-0000-4000-8000-00000000e001'::uuid,
    ord,
    full_name,
    full_name,
    dob,
    gender,
    md5(code),
    md5('MOCK-SCHOOL:' || code),
    'MOCK-3A',
    'mock-3a',
    parent_name,
    '+8490***' || lpad(ord::text, 3, '0'),
    now() + interval '1 year',
    now(),
    now()
FROM mock_students
ON CONFLICT (id) DO UPDATE SET
    student_id = EXCLUDED.student_id,
    class_id = EXCLUDED.class_id,
    full_name_masked = EXCLUDED.full_name_masked,
    updated_at = now();

WITH unichim_phone AS (
    SELECT
        '0908888111' AS normalized_phone,
        encode(extensions.digest('PARENT_PHONE|0908888111', 'sha256'), 'hex') AS phone_hash
),
pending_activity_student AS (
    SELECT
        3 AS ord,
        'MOCK-STU-003' AS code,
        'Le Minh Chau' AS full_name,
        '2018-03-13'::date AS dob,
        'FEMALE' AS gender,
        'Uni Chim Pending Parent' AS parent_name
)
INSERT INTO booking_roster_students (
    id, operation_plan_id, school_id, student_id, class_id, import_batch_id, row_number,
    full_name_encrypted, full_name_masked, date_of_birth_encrypted, gender,
    student_code_hash, roster_identity_hash, class_name, normalized_class_name,
    parent_name_encrypted, parent_phone_encrypted, parent_phone_masked, parent_phone_hash,
    identity_number_hash, fallback_key_hash, retention_expires_at, roster_status,
    anonymized_at, created_at, updated_at
)
SELECT
    '00000000-0000-4000-8000-000000003011'::uuid,
    '00000000-0000-4000-8000-00000000b002'::uuid,
    '00000000-0000-4000-8000-00000000f001'::uuid,
    '00000000-0000-4000-8000-000000001003'::uuid,
    '00000000-0000-4000-8000-00000000c001'::uuid,
    '00000000-0000-4000-8000-00000000e002'::uuid,
    1,
    pas.full_name,
    pas.full_name,
    pas.dob::text,
    pas.gender,
    md5(pas.code || ':PENDING-LINK-ACTIVITY'),
    md5('MOCK-SCHOOL:' || pas.code || ':PENDING-LINK-ACTIVITY'),
    'MOCK-3A',
    'mock-3a',
    pas.parent_name,
    NULL,
    '+8490***111',
    up.phone_hash,
    NULL,
    encode(extensions.digest(
        '00000000-0000-4000-8000-00000000b002'
        || '|' || upper(regexp_replace(pas.full_name, '\s+', ' ', 'g'))
        || '|' || pas.dob::text
        || '|' || up.normalized_phone,
        'sha256'
    ), 'hex'),
    now() + interval '1 year',
    'ACTIVE',
    NULL,
    now(),
    now()
FROM pending_activity_student pas
CROSS JOIN unichim_phone up
ON CONFLICT (id) DO UPDATE SET
    operation_plan_id = EXCLUDED.operation_plan_id,
    student_id = EXCLUDED.student_id,
    full_name_masked = EXCLUDED.full_name_masked,
    date_of_birth_encrypted = EXCLUDED.date_of_birth_encrypted,
    parent_phone_encrypted = EXCLUDED.parent_phone_encrypted,
    parent_phone_masked = EXCLUDED.parent_phone_masked,
    parent_phone_hash = EXCLUDED.parent_phone_hash,
    identity_number_hash = EXCLUDED.identity_number_hash,
    fallback_key_hash = EXCLUDED.fallback_key_hash,
    roster_status = 'ACTIVE',
    anonymized_at = NULL,
    updated_at = now();

WITH unichim_phone AS (
    SELECT
        '0908888111' AS normalized_phone,
        encode(extensions.digest('PARENT_PHONE|0908888111', 'sha256'), 'hex') AS phone_hash
),
unichim_pending_students(ord, full_name, dob) AS (
    VALUES
        (1, 'Nguyen Van An', '2018-01-11'::date),
        (2, 'Tran Thi Binh', '2018-02-12'::date)
)
UPDATE booking_roster_students brs
SET parent_phone_hash = up.phone_hash,
    parent_phone_encrypted = NULL,
    parent_phone_masked = '+8490***111',
    identity_number_hash = NULL,
    fallback_key_hash = encode(extensions.digest(
        '00000000-0000-4000-8000-00000000b001'
        || '|' || upper(regexp_replace(ups.full_name, '\s+', ' ', 'g'))
        || '|' || ups.dob::text
        || '|' || up.normalized_phone,
        'sha256'
    ), 'hex'),
    updated_at = now()
FROM unichim_phone up
JOIN unichim_pending_students ups ON true
WHERE brs.id = ('00000000-0000-4000-8000-000000003' || lpad(ups.ord::text, 3, '0'))::uuid
  AND brs.roster_status = 'ACTIVE';

WITH mock_students(ord) AS (SELECT generate_series(1, 10))
UPDATE booking_roster_students brs
SET profile_image_url = 's3://ventourkids-mock/faces/mock-student-' || lpad(ms.ord::text, 3, '0') || '.jpg',
    profile_image_uploaded_at = now(),
    updated_at = now()
FROM mock_students ms
WHERE COALESCE(brs.student_id, brs.id) = ('00000000-0000-4000-8000-000000001' || lpad(ms.ord::text, 3, '0'))::uuid
  AND brs.roster_status = 'ACTIVE';

WITH mock_students(ord) AS (SELECT generate_series(1, 10)),
vectors AS (
    SELECT
        ord,
        ('[' || string_agg(CASE WHEN dim = ord THEN '1.0000000000' ELSE '0.0000000000' END, ',' ORDER BY dim) || ']')::extensions.vector AS embedding
    FROM mock_students
    CROSS JOIN generate_series(1, 512) AS dim
    GROUP BY ord
)
UPDATE face_embedding fe
SET is_primary = false,
    status = 'REVOKED'
WHERE fe.roster_student_id IN (
    SELECT ('00000000-0000-4000-8000-000000003' || lpad(ord::text, 3, '0'))::uuid
    FROM mock_students
)
AND fe.id NOT IN (
    SELECT ('00000000-0000-4000-8000-000000006' || lpad(ord::text, 3, '0'))::uuid
    FROM mock_students
);

WITH mock_students(ord) AS (SELECT generate_series(1, 10)),
vectors AS (
    SELECT
        ord,
        ('[' || string_agg(CASE WHEN dim = ord THEN '1.0000000000' ELSE '0.0000000000' END, ',' ORDER BY dim) || ']')::extensions.vector AS embedding
    FROM mock_students
    CROSS JOIN generate_series(1, 512) AS dim
    GROUP BY ord
)
INSERT INTO face_embedding (id, roster_student_id, embedding, quality_score, is_primary, status, created_at)
SELECT
    ('00000000-0000-4000-8000-000000006' || lpad(ord::text, 3, '0'))::uuid,
    ('00000000-0000-4000-8000-000000003' || lpad(ord::text, 3, '0'))::uuid,
    embedding,
    0.95,
    true,
    'ACTIVE',
    now()
FROM vectors
ON CONFLICT (id) DO UPDATE SET status = 'ACTIVE', is_primary = true;

WITH mock_students(ord) AS (SELECT generate_series(1, 10)),
consents AS (
    SELECT ord, consent_type
    FROM mock_students
    CROSS JOIN (VALUES ('FACE_ATTENDANCE'), ('MEDIA_AND_LIVESTREAM'), ('INDIVIDUAL_TRACKER')) AS c(consent_type)
)
INSERT INTO parent.child_consents (id, student_id, school_id, consent_type, status, confirmed_by, confirmed_at, created_at, updated_at)
SELECT
    md5('mock-consent-' || ord || '-' || consent_type)::uuid,
    ('00000000-0000-4000-8000-000000001' || lpad(ord::text, 3, '0'))::uuid,
    '00000000-0000-4000-8000-00000000f001'::uuid,
    consent_type,
    CASE WHEN consent_type = 'INDIVIDUAL_TRACKER' THEN 'NOT_APPLICABLE' ELSE 'GRANTED' END,
    '00000000-0000-4000-8000-00000000a004',
    now(),
    now(),
    now()
FROM consents
ON CONFLICT (student_id, consent_type) DO UPDATE SET status = EXCLUDED.status, updated_at = now();

INSERT INTO parent.parent_child_links (id, parent_user_id, student_id, school_id, link_status, linked_at, created_at, updated_at)
VALUES
    (
        '00000000-0000-4000-8000-00000000f901',
        '00000000-0000-4000-8000-00000000a002',
        '00000000-0000-4000-8000-000000001001',
        '00000000-0000-4000-8000-00000000f001',
        'ACTIVE',
        now(),
        now(),
        now()
    ),
    (
        '00000000-0000-4000-8000-00000000f902',
        '27281913-9f97-4a5e-8b37-af036422f02b',
        '00000000-0000-4000-8000-000000001001',
        '00000000-0000-4000-8000-00000000f001',
        'ACTIVE',
        now(),
        now(),
        now()
    ),
    (
        '00000000-0000-4000-8000-00000000f903',
        '27281913-9f97-4a5e-8b37-af036422f02b',
        '00000000-0000-4000-8000-000000001002',
        '00000000-0000-4000-8000-00000000f001',
        'ACTIVE',
        now(),
        now(),
        now()
    )
ON CONFLICT (parent_user_id, student_id) DO UPDATE SET link_status = 'ACTIVE', updated_at = now();

INSERT INTO parent_trip_links (
    id, parent_profile_id, operation_plan_id, roster_student_id, status,
    guardian_name, relationship, contact_phone, note, linked_at, created_at, updated_at
)
VALUES
    (
        '00000000-0000-4000-8000-00000000f911',
        '00000000-0000-4000-8000-00000000a201',
        '00000000-0000-4000-8000-00000000b001',
        '00000000-0000-4000-8000-000000003001',
        'ACTIVE',
        'Mock Parent',
        'Parent',
        '+84909999002',
        'Seeded mock parent trip link',
        now(),
        now(),
        now()
    ),
    (
        '00000000-0000-4000-8000-00000000f912',
        '00000000-0000-4000-8000-00000000a202',
        '00000000-0000-4000-8000-00000000b001',
        '00000000-0000-4000-8000-000000003001',
        'ACTIVE',
        'Uni Chim Parent',
        'Parent',
        '+84908888111',
        'Seeded unichim parent trip link',
        now(),
        now(),
        now()
    ),
    (
        '00000000-0000-4000-8000-00000000f913',
        '00000000-0000-4000-8000-00000000a202',
        '00000000-0000-4000-8000-00000000b001',
        '00000000-0000-4000-8000-000000003002',
        'ACTIVE',
        'Uni Chim Parent',
        'Parent',
        '+84908888111',
        'Seeded unichim parent trip link for second mock student',
        now(),
        now(),
        now()
    )
ON CONFLICT (id) DO UPDATE SET
    status = 'ACTIVE',
    revoked_at = NULL,
    updated_at = now();

UPDATE parent_trip_links
SET status = 'REVOKED',
    revoked_at = now(),
    updated_at = now()
WHERE parent_profile_id = '00000000-0000-4000-8000-00000000a202'
  AND operation_plan_id = '00000000-0000-4000-8000-00000000b002'
  AND roster_student_id = '00000000-0000-4000-8000-000000003011'
  AND status = 'ACTIVE';

INSERT INTO document_metadata (id, bucket_name, object_key, storage_provider, mime_type, size_bytes, visibility, original_filename, created_at)
VALUES (
    '00000000-0000-4000-8000-00000000d101',
    'ventourkids-mock',
    'media/mock-tour-photo-001.jpg',
    'S3',
    'image/jpeg',
    102400,
    'PRIVATE',
    'mock-tour-photo-001.jpg',
    now()
)
ON CONFLICT (id) DO NOTHING;

INSERT INTO tour_media (id, tour_id, document_metadata_id, uploader_account_id, uploader_role, media_type, caption, status, face_processing_status, captured_at, created_at, updated_at)
VALUES (
    '00000000-0000-4000-8000-00000000d201',
    '00000000-0000-4000-8000-00000000b001',
    '00000000-0000-4000-8000-00000000d101',
    '00000000-0000-4000-8000-00000000a001',
    'TEACHER',
    'IMAGE',
    'Mock students visiting the museum',
    'APPROVED',
    'COMPLETED',
    now(),
    now(),
    now()
)
ON CONFLICT (id) DO UPDATE SET status = 'APPROVED', updated_at = now();

WITH mock_students(ord) AS (SELECT generate_series(1, 3))
INSERT INTO media_face_matches (id, media_id, student_id, student_display_name, confidence, match_status, provider, created_at)
SELECT
    ('00000000-0000-4000-8000-00000000d3' || lpad(ord::text, 2, '0'))::uuid,
    '00000000-0000-4000-8000-00000000d201'::uuid,
    brs.id,
    brs.full_name_masked,
    0.93,
    'MATCHED',
    'MOCK',
    now()
FROM mock_students ms
JOIN booking_roster_students brs
  ON COALESCE(brs.student_id, brs.id) = ('00000000-0000-4000-8000-000000001' || lpad(ms.ord::text, 3, '0'))::uuid
 AND brs.operation_plan_id = '00000000-0000-4000-8000-00000000b001'
 AND brs.roster_status = 'ACTIVE'
ON CONFLICT (id) DO UPDATE SET confidence = EXCLUDED.confidence;

INSERT INTO elasticsearch_sync_outbox (id, event_type, aggregate_type, aggregate_id, payload, sync_status, retry_count, created_at)
SELECT
    ('00000000-0000-4000-8000-000000007' || lpad(ord::text, 3, '0'))::uuid,
    'ROSTER_IMPORTED',
    'STUDENT',
    ('00000000-0000-4000-8000-000000001' || lpad(ord::text, 3, '0'))::uuid,
    jsonb_build_object('studentId', ('00000000-0000-4000-8000-000000001' || lpad(ord::text, 3, '0'))::uuid),
    'PENDING',
    0,
    now()
FROM generate_series(1, 10) AS ord
ON CONFLICT (id) DO UPDATE SET sync_status = 'PENDING', retry_count = 0, last_error = NULL, created_at = now();

INSERT INTO elasticsearch_sync_outbox (id, event_type, aggregate_type, aggregate_id, payload, sync_status, retry_count, created_at)
VALUES (
    '00000000-0000-4000-8000-000000007901',
    'MEDIA_APPROVED',
    'MEDIA',
    '00000000-0000-4000-8000-00000000d201',
    jsonb_build_object('mediaId', '00000000-0000-4000-8000-00000000d201'::uuid),
    'PENDING',
    0,
    now()
)
ON CONFLICT (id) DO UPDATE SET sync_status = 'PENDING', retry_count = 0, last_error = NULL, created_at = now();

COMMIT;
