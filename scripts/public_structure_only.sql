--
-- PostgreSQL database dump
--

\restrict ZdbmfiJgk5maRFkk0jOIwtocwc1SkMa17ujzz0V1WWNaxqmaCUi6CsP0kzuDJDO

-- Dumped from database version 17.6
-- Dumped by pg_dump version 17.11 (Debian 17.11-1.pgdg13+2)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Name: public; Type: SCHEMA; Schema: -; Owner: -
--

CREATE SCHEMA public;


SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: account_roles; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.account_roles (
    account_id uuid NOT NULL,
    role_id uuid NOT NULL,
    assigned_at timestamp with time zone NOT NULL
);


--
-- Name: accounts; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.accounts (
    id uuid NOT NULL,
    phone_number character varying(20),
    password_hash character varying(255),
    full_name character varying(255),
    status character varying(64) DEFAULT 'ACTIVE'::character varying NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    username character varying(50),
    email character varying(254),
    terms_accepted_at timestamp with time zone,
    terms_version character varying(40),
    auth_provider character varying(32) DEFAULT 'LOCAL'::character varying NOT NULL,
    must_change_password boolean DEFAULT false NOT NULL,
    invitation_activated_at timestamp with time zone,
    CONSTRAINT ck_accounts_auth_identifier CHECK (((phone_number IS NOT NULL) OR (email IS NOT NULL))),
    CONSTRAINT ck_accounts_auth_provider CHECK (((auth_provider)::text = ANY (ARRAY[('LOCAL'::character varying)::text, ('GOOGLE'::character varying)::text, ('FACEBOOK'::character varying)::text])))
);


--
-- Name: COLUMN accounts.must_change_password; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.accounts.must_change_password IS 'True for provisioned parent/teacher accounts that must activate via invitation link before normal login';


--
-- Name: COLUMN accounts.invitation_activated_at; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.accounts.invitation_activated_at IS 'Timestamp when the account was first activated via invitation set-password flow';


--
-- Name: activity_templates; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.activity_templates (
    id uuid NOT NULL,
    created_at timestamp(6) with time zone NOT NULL,
    detail text,
    name character varying(200) NOT NULL,
    status character varying(20) NOT NULL,
    updated_at timestamp(6) with time zone NOT NULL,
    destination_id uuid NOT NULL,
    kind character varying(20) DEFAULT 'NORMAL'::character varying NOT NULL,
    name_i18n jsonb DEFAULT '{}'::jsonb,
    description_i18n jsonb DEFAULT '{}'::jsonb,
    learning_objective_i18n jsonb DEFAULT '{}'::jsonb,
    CONSTRAINT activity_templates_status_check CHECK (((status)::text = ANY (ARRAY[('ACTIVE'::character varying)::text, ('INACTIVE'::character varying)::text])))
);


--
-- Name: ai_conversation; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.ai_conversation (
    id uuid NOT NULL,
    account_id uuid,
    created_at timestamp(6) with time zone NOT NULL,
    session_id character varying(64) NOT NULL,
    status character varying(16) NOT NULL,
    updated_at timestamp(6) with time zone NOT NULL
);


--
-- Name: ai_knowledge_chunk; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.ai_knowledge_chunk (
    id uuid NOT NULL,
    answer text NOT NULL,
    audience text NOT NULL,
    chunk_key character varying(64) NOT NULL,
    created_at timestamp(6) with time zone NOT NULL,
    enabled boolean NOT NULL,
    placeholder boolean NOT NULL,
    question text NOT NULL,
    section character varying(120) NOT NULL,
    sort_order integer NOT NULL,
    source_ref character varying(64),
    source_type character varying(32) NOT NULL,
    updated_at timestamp(6) with time zone NOT NULL,
    updated_by uuid,
    embedding extensions.vector(1536),
    embedding_model character varying(64),
    embedding_content_hash character varying(64),
    document_metadata_id uuid
);


--
-- Name: ai_message; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.ai_message (
    id uuid NOT NULL,
    content text NOT NULL,
    conversation_id uuid NOT NULL,
    created_at timestamp(6) with time zone NOT NULL,
    grounded boolean,
    response_type character varying(32),
    role character varying(16) NOT NULL
);


--
-- Name: attendance_records; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.attendance_records (
    id uuid NOT NULL,
    session_id uuid NOT NULL,
    student_id uuid NOT NULL,
    final_status character varying(30) DEFAULT 'PENDING'::character varying NOT NULL,
    method character varying(40) DEFAULT 'MANUAL_REQUIRED'::character varying NOT NULL,
    confidence numeric(8,6),
    source_match_log_id uuid,
    override_reason text,
    overridden_by uuid,
    overridden_at timestamp with time zone,
    recorded_at timestamp with time zone,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    checkpoint_id uuid,
    CONSTRAINT ck_attendance_records_method CHECK (((method)::text = ANY (ARRAY[('FACE_RECOGNITION'::character varying)::text, ('LOW_CONFIDENCE'::character varying)::text, ('NOT_MATCHED'::character varying)::text, ('MANUAL_REQUIRED'::character varying)::text, ('MANUAL_OVERRIDE'::character varying)::text, ('OFFLINE_SYNC'::character varying)::text]))),
    CONSTRAINT ck_attendance_records_status CHECK (((final_status)::text = ANY (ARRAY[('PENDING'::character varying)::text, ('PRESENT'::character varying)::text, ('ABSENT'::character varying)::text, ('LATE'::character varying)::text])))
);


--
-- Name: attendance_sessions; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.attendance_sessions (
    id uuid NOT NULL,
    tour_id uuid NOT NULL,
    school_id uuid,
    session_type character varying(30) DEFAULT 'FACE'::character varying NOT NULL,
    status character varying(30) DEFAULT 'OPEN'::character varying NOT NULL,
    started_by uuid NOT NULL,
    closed_by uuid,
    started_at timestamp with time zone DEFAULT now() NOT NULL,
    closed_at timestamp with time zone,
    summary jsonb,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    operation_checkpoint_id uuid,
    operation_vehicle_id uuid,
    operation_plan_item_id uuid,
    session_name character varying(120),
    CONSTRAINT ck_attendance_sessions_status CHECK (((status)::text = ANY (ARRAY[('OPEN'::character varying)::text, ('CLOSED'::character varying)::text, ('CANCELLED'::character varying)::text]))),
    CONSTRAINT ck_attendance_sessions_type CHECK (((session_type)::text = ANY (ARRAY[('FACE'::character varying)::text, ('MANUAL'::character varying)::text, ('MIXED'::character varying)::text])))
);


--
-- Name: COLUMN attendance_sessions.operation_vehicle_id; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.attendance_sessions.operation_vehicle_id IS 'Vehicle scope for this session; allows multiple operators to join the same OPEN session for the same vehicle+checkpoint';


--
-- Name: COLUMN attendance_sessions.operation_plan_item_id; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.attendance_sessions.operation_plan_item_id IS 'Planned ATTENDANCE item that authorized this runtime session; null only for legacy history';


--
-- Name: COLUMN attendance_sessions.session_name; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.attendance_sessions.session_name IS 'Operator-provided display name for an attendance session at a checkpoint.';


--
-- Name: audit_logs; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.audit_logs (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    domain character varying(40) NOT NULL,
    action character varying(80) NOT NULL,
    actor_account_id uuid,
    target_id uuid,
    target_type character varying(40),
    from_status character varying(40),
    to_status character varying(40),
    reason text,
    payload jsonb DEFAULT '{}'::jsonb,
    created_at timestamp with time zone DEFAULT now() NOT NULL
);


--
-- Name: authorization_records; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.authorization_records (
    id uuid NOT NULL,
    operation_plan_id uuid NOT NULL,
    roster_student_id uuid NOT NULL,
    scope character varying(40) NOT NULL,
    authorized boolean NOT NULL,
    confirmation_channel character varying(32) NOT NULL,
    confirmation_note text,
    reason text,
    evidence_document_id uuid,
    confirmed_by uuid,
    confirmed_at timestamp with time zone DEFAULT now() NOT NULL,
    superseded_at timestamp with time zone,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    consent_proof jsonb DEFAULT '{}'::jsonb NOT NULL,
    CONSTRAINT authorization_records_channel_chk CHECK (((confirmation_channel)::text = ANY (ARRAY[('SCHOOL_ONLINE'::character varying)::text, ('PHONE_PROXY'::character varying)::text, ('PARENT_ONLINE'::character varying)::text, ('DEADLINE_TIMEOUT'::character varying)::text]))),
    CONSTRAINT authorization_records_scope_chk CHECK (((scope)::text = ANY (ARRAY[('FACE_ATTENDANCE'::character varying)::text, ('GPS_TRACKING'::character varying)::text, ('MEDIA_VISIBILITY'::character varying)::text, ('LIVESTREAM_ACCESS'::character varying)::text])))
);


--
-- Name: TABLE authorization_records; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON TABLE public.authorization_records IS 'BR-23/24/29 school-managed paper authorization per student×tour×scope; immutable append-only';


--
-- Name: COLUMN authorization_records.confirmation_channel; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.authorization_records.confirmation_channel IS 'SCHOOL_ONLINE | PHONE_PROXY | PARENT_ONLINE | DEADLINE_TIMEOUT (auto FACE decline after consent package deadline)';


--
-- Name: COLUMN authorization_records.confirmed_by; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.authorization_records.confirmed_by IS 'Account that confirmed the decision when available; NULL for a roster parent verified by public-link SMS OTP.';


--
-- Name: COLUMN authorization_records.superseded_at; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.authorization_records.superseded_at IS 'Set when a newer record for same plan+student+scope is created (BR-29)';


--
-- Name: COLUMN authorization_records.consent_proof; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.authorization_records.consent_proof IS 'Immutable delivery/OTP/version/snapshot evidence for this parent-confirmed scope.';


--
-- Name: blog_posts; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.blog_posts (
    id uuid NOT NULL,
    author_id uuid NOT NULL,
    author_name character varying(120) NOT NULL,
    category character varying(30) NOT NULL,
    content text NOT NULL,
    cover_image_url character varying(1000),
    created_at timestamp(6) with time zone NOT NULL,
    excerpt character varying(500) NOT NULL,
    published_at timestamp(6) with time zone,
    slug character varying(180) NOT NULL,
    status character varying(20) NOT NULL,
    title character varying(200) NOT NULL,
    updated_at timestamp(6) with time zone NOT NULL,
    media jsonb DEFAULT '[]'::jsonb NOT NULL,
    interactions jsonb DEFAULT '{}'::jsonb NOT NULL,
    title_i18n jsonb DEFAULT '{}'::jsonb,
    excerpt_i18n jsonb DEFAULT '{}'::jsonb,
    content_i18n jsonb DEFAULT '{}'::jsonb,
    CONSTRAINT blog_posts_category_check CHECK (((category)::text = ANY (ARRAY[('NEWS'::character varying)::text, ('ANNOUNCEMENT'::character varying)::text, ('POLICY_UPDATE'::character varying)::text, ('TOUR_STORY'::character varying)::text]))),
    CONSTRAINT blog_posts_status_check CHECK (((status)::text = ANY (ARRAY[('DRAFT'::character varying)::text, ('PUBLISHED'::character varying)::text, ('ARCHIVED'::character varying)::text])))
);


--
-- Name: booking_roster_accompanying; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.booking_roster_accompanying (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    school_id uuid NOT NULL,
    import_batch_id uuid,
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
    email_encrypted character varying(512),
    CONSTRAINT chk_accompanying_provision_status CHECK (((account_provision_status)::text = ANY (ARRAY[('PENDING'::character varying)::text, ('PROVISIONED'::character varying)::text, ('LINKED_EXISTING'::character varying)::text, ('FAILED'::character varying)::text, ('NOT_REQUIRED'::character varying)::text]))),
    CONSTRAINT chk_accompanying_role CHECK (((participant_role)::text = ANY (ARRAY[('TEACHER'::character varying)::text, ('HOMEROOM_TEACHER'::character varying)::text, ('ACCOMPANYING_PARENT'::character varying)::text, ('TOUR_GUIDE'::character varying)::text, ('MEDICAL_STAFF'::character varying)::text]))),
    CONSTRAINT chk_accompanying_roster_status CHECK (((roster_status)::text = ANY (ARRAY[('ACTIVE'::character varying)::text, ('WITHDRAWN'::character varying)::text, ('ANONYMIZED'::character varying)::text, ('DELETED'::character varying)::text])))
);


--
-- Name: TABLE booking_roster_accompanying; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON TABLE public.booking_roster_accompanying IS 'Người lớn đi chuyến (GV trường cử, PH đi cùng, HDV/y tế khai trong roster). PII mã hoá; gán xe qua operation_vehicle_id. Import qua roster_import_batches.';


--
-- Name: booking_roster_students; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.booking_roster_students (
    id uuid NOT NULL,
    school_id uuid NOT NULL,
    import_batch_id uuid NOT NULL,
    row_number integer NOT NULL,
    full_name_encrypted character varying(512) NOT NULL,
    full_name_masked character varying(160),
    date_of_birth_encrypted character varying(255),
    gender character varying(20),
    student_code_hash character varying(128),
    roster_identity_hash character varying(128) NOT NULL,
    class_name character varying(80) NOT NULL,
    normalized_class_name character varying(80) NOT NULL,
    parent_name_encrypted character varying(512),
    parent_phone_encrypted character varying(255),
    parent_phone_masked character varying(32),
    notes_encrypted character varying(1000),
    roster_status character varying(32) DEFAULT 'ACTIVE'::character varying NOT NULL,
    retention_expires_at timestamp with time zone NOT NULL,
    anonymized_at timestamp with time zone,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    student_id uuid,
    class_id uuid,
    profile_image_url text,
    profile_image_document_metadata_id uuid,
    profile_image_uploaded_at timestamp with time zone,
    parent_phone_hash character varying(128),
    identity_number_hash character varying(128),
    fallback_key_hash character varying(128),
    operation_plan_id uuid NOT NULL,
    face_samples jsonb DEFAULT '[]'::jsonb NOT NULL,
    parent_email_encrypted character varying(512),
    parent_email_hash character varying(128),
    CONSTRAINT chk_booking_roster_students_status CHECK (((roster_status)::text = ANY (ARRAY[('ACTIVE'::character varying)::text, ('ANONYMIZED'::character varying)::text, ('DELETED'::character varying)::text])))
);


--
-- Name: booking_transfer_histories; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.booking_transfer_histories (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    booking_id uuid NOT NULL,
    from_sales_profile_id uuid,
    to_sales_profile_id uuid,
    assignment_type character varying(30) NOT NULL,
    triggered_by_account_id uuid,
    reason character varying(1000),
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT chk_transfer_assignment_type CHECK (((assignment_type)::text = ANY (ARRAY['AUTO_ASSIGN'::text, 'SALE_DECLINE'::text, 'MANAGER_REASSIGN'::text])))
);


--
-- Name: TABLE booking_transfer_histories; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON TABLE public.booking_transfer_histories IS 'Audit trail for every booking assignment change (auto-assign, sale decline, manager override).';


--
-- Name: booking_versions; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.booking_versions (
    id uuid NOT NULL,
    created_at timestamp(6) with time zone NOT NULL,
    deposit_amount numeric(14,2) NOT NULL,
    number_of_students integer NOT NULL,
    position_title character varying(100),
    price_per_student numeric(14,2) NOT NULL,
    representative_full_name character varying(200),
    representative_gender character varying(20),
    status character varying(40) NOT NULL,
    updated_at timestamp(6) with time zone NOT NULL,
    version_no integer NOT NULL,
    booking_id uuid NOT NULL,
    deposit_percent numeric(5,2),
    other_info character varying(2000),
    decision_source character varying(30),
    decision_note character varying(1000),
    decided_at timestamp with time zone,
    vehicles jsonb DEFAULT '[]'::jsonb NOT NULL,
    additional_items jsonb DEFAULT '[]'::jsonb NOT NULL,
    itinerary jsonb DEFAULT '[]'::jsonb NOT NULL,
    number_of_teachers integer DEFAULT 0 NOT NULL,
    number_of_parents integer DEFAULT 0 NOT NULL,
    price_per_teacher numeric(14,2) DEFAULT 0 NOT NULL,
    price_per_parent numeric(14,2) DEFAULT 0 NOT NULL,
    CONSTRAINT booking_versions_status_check CHECK (((status)::text = ANY (ARRAY[('SENT'::character varying)::text, ('ACCEPTED'::character varying)::text, ('VOID'::character varying)::text])))
);


--
-- Name: COLUMN booking_versions.price_per_teacher; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.booking_versions.price_per_teacher IS 'Đơn giá / giáo viên trên đề xuất-hợp đồng. 0 = miễn phí (FOC).';


--
-- Name: COLUMN booking_versions.price_per_parent; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.booking_versions.price_per_parent IS 'Đơn giá / phụ huynh trên đề xuất-hợp đồng. 0 = miễn phí (FOC).';


--
-- Name: bookings; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.bookings (
    id uuid NOT NULL,
    confirmed_by_profile_id uuid,
    status character varying(40) DEFAULT 'DRAFT'::character varying NOT NULL,
    confirmed_at timestamp with time zone,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    desired_tour_date date NOT NULL,
    expected_student_count integer NOT NULL,
    sales_staff_profile_id uuid,
    school_representative_profile_id uuid NOT NULL,
    special_requirements character varying(2000),
    target_grade character varying(40),
    tour_package_id uuid,
    version bigint NOT NULL,
    academic_year character varying(20),
    school_id uuid,
    tour_request_id uuid,
    channel character varying(20) DEFAULT 'ONLINE'::character varying NOT NULL,
    expected_teacher_count integer DEFAULT 0 NOT NULL,
    expected_parent_count integer DEFAULT 0 NOT NULL,
    declined_by_sales_ids jsonb DEFAULT '[]'::jsonb NOT NULL,
    created_by_sales_profile_id uuid
);


--
-- Name: COLUMN bookings.status; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.bookings.status IS 'Booking lifecycle. Contract review/signing uses contracts.status; booking goes ACCEPTED → CONFIRMED on finalize.';


--
-- Name: COLUMN bookings.declined_by_sales_ids; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.bookings.declined_by_sales_ids IS 'Array of sales_staff_profile UUIDs that have declined this booking. Auto-assign skips these.';


--
-- Name: COLUMN bookings.created_by_sales_profile_id; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.bookings.created_by_sales_profile_id IS 'ID of Sales Staff who originally created an OFFLINE booking. Immutable after creation.';


--
-- Name: contract_templates; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.contract_templates (
    id uuid NOT NULL,
    content text,
    name character varying(200) NOT NULL,
    version integer DEFAULT 1 NOT NULL,
    status character varying(20) DEFAULT 'ACTIVE'::character varying NOT NULL,
    created_at timestamp with time zone,
    updated_at timestamp with time zone
);


--
-- Name: contracts; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.contracts (
    id uuid NOT NULL,
    status character varying(40) DEFAULT 'DRAFT'::character varying NOT NULL,
    signed_file_id uuid,
    signed_file_name character varying(255),
    signed_file_url character varying(1000),
    signed_at timestamp with time zone,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    content text,
    rejection_reason character varying(2000),
    reviewed_at timestamp(6) with time zone,
    reviewed_by_tour_manager_profile_id uuid,
    signed_document_id uuid,
    submitted_at timestamp(6) with time zone,
    booking_version_id uuid NOT NULL,
    contract_template_id uuid,
    template_version integer,
    variables jsonb,
    confirmed_total_amount numeric(14,2),
    confirmed_deposit_amount numeric(14,2),
    confirmed_currency character varying(8),
    amounts_confirmed_at timestamp with time zone,
    amounts_confirmed_by uuid,
    revenue_recognized_at timestamp with time zone,
    cancellation_policy_snapshot jsonb,
    CONSTRAINT ck_contracts_status CHECK (((status)::text = ANY (ARRAY['DRAFT'::text, 'PENDING_REVIEW'::text, 'APPROVED_FOR_SIGNING'::text, 'SIGNED'::text, 'TERMINATED'::text, 'REJECTED'::text, 'SUBMITTED'::text, 'APPROVED'::text])))
);


--
-- Name: COLUMN contracts.confirmed_total_amount; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.contracts.confirmed_total_amount IS 'Sales-confirmed contract total — source of truth for revenue (may differ from proposal/OCR)';


--
-- Name: COLUMN contracts.confirmed_deposit_amount; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.contracts.confirmed_deposit_amount IS 'Sales-confirmed deposit amount';


--
-- Name: COLUMN contracts.confirmed_currency; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.contracts.confirmed_currency IS 'Sales-confirmed currency (default VND)';


--
-- Name: COLUMN contracts.amounts_confirmed_at; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.contracts.amounts_confirmed_at IS 'When Sales confirmed amounts before finalize';


--
-- Name: COLUMN contracts.amounts_confirmed_by; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.contracts.amounts_confirmed_by IS 'Account that confirmed contract amounts (Sales)';


--
-- Name: COLUMN contracts.revenue_recognized_at; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.contracts.revenue_recognized_at IS 'Set on finalize when booking is CONFIRMED; recognized revenue = confirmed_total_amount';


--
-- Name: CONSTRAINT ck_contracts_status ON contracts; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON CONSTRAINT ck_contracts_status ON public.contracts IS 'Contract lifecycle statuses including TERMINATED after late tour cancellation.';


--
-- Name: data_anonymization_requests; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.data_anonymization_requests (
    id uuid NOT NULL,
    requester_account_id uuid NOT NULL,
    target_account_id uuid NOT NULL,
    status character varying(40) NOT NULL,
    reason character varying(500),
    resolved_by uuid,
    resolved_at timestamp with time zone,
    created_at timestamp with time zone NOT NULL,
    CONSTRAINT ck_data_anonymization_requests_status CHECK (((status)::text = ANY (ARRAY[('REQUESTED'::character varying)::text, ('APPROVED'::character varying)::text, ('COMPLETED'::character varying)::text, ('REJECTED'::character varying)::text])))
);


--
-- Name: destinations; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.destinations (
    id uuid NOT NULL,
    address character varying(500),
    contact_full_name character varying(200),
    created_at timestamp(6) with time zone NOT NULL,
    email character varying(254),
    last_updated_price numeric(14,2),
    latitude double precision,
    longitude double precision,
    destination_name character varying(200) NOT NULL,
    phone character varying(20),
    status character varying(20) NOT NULL,
    updated_at timestamp(6) with time zone NOT NULL,
    name_i18n jsonb DEFAULT '{}'::jsonb,
    address_i18n jsonb DEFAULT '{}'::jsonb,
    CONSTRAINT destinations_status_check CHECK (((status)::text = ANY (ARRAY[('ACTIVE'::character varying)::text, ('INACTIVE'::character varying)::text])))
);


--
-- Name: device_tokens; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.device_tokens (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    account_id uuid NOT NULL,
    token character varying(512) NOT NULL,
    platform character varying(20) DEFAULT 'ANDROID'::character varying NOT NULL,
    device_id character varying(120),
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL
);


--
-- Name: document_metadata; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.document_metadata (
    id uuid NOT NULL,
    bucket_name character varying(255) NOT NULL,
    checksum_sha256 character varying(64),
    created_at timestamp(6) with time zone NOT NULL,
    etag character varying(255),
    mime_type character varying(100) NOT NULL,
    object_key character varying(1024) NOT NULL,
    original_filename character varying(255),
    size_bytes bigint NOT NULL,
    storage_provider character varying(50) NOT NULL,
    version_id character varying(255),
    visibility character varying(20) NOT NULL
);


--
-- Name: face_embedding; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.face_embedding (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    roster_student_id uuid NOT NULL,
    embedding extensions.vector(512) NOT NULL,
    quality_score numeric(5,4),
    is_primary boolean DEFAULT false NOT NULL,
    status character varying(30) DEFAULT 'ACTIVE'::character varying NOT NULL,
    created_at timestamp without time zone DEFAULT now() NOT NULL,
    model_name character varying(64),
    model_version character varying(64),
    embedding_source character varying(32) NOT NULL,
    CONSTRAINT ck_face_embedding_source CHECK (((embedding_source)::text = ANY (ARRAY[('MOBILE_ONNX'::character varying)::text, ('SERVER_INSIGHTFACE'::character varying)::text])))
);


--
-- Name: incident_reports; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.incident_reports (
    id uuid NOT NULL,
    tour_id uuid NOT NULL,
    tour_instance_id uuid,
    reporter_id uuid NOT NULL,
    reporter_role character varying(30) NOT NULL,
    incident_type character varying(30) NOT NULL,
    severity character varying(20) NOT NULL,
    status character varying(20) DEFAULT 'OPEN'::character varying NOT NULL,
    title character varying(300) NOT NULL,
    description text,
    incident_time timestamp with time zone NOT NULL,
    location_text character varying(500),
    latitude double precision,
    longitude double precision,
    affected_student_ids text,
    last_checkpoint_id uuid,
    last_tracker_snapshot text,
    acknowledged_by uuid,
    acknowledged_at timestamp with time zone,
    resolved_by uuid,
    resolved_at timestamp with time zone,
    resolution_note text,
    is_offline_created boolean DEFAULT false NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    operation_plan_id uuid,
    idempotency_key character varying(120),
    affected_roster_student_ids uuid[] DEFAULT '{}'::uuid[] NOT NULL,
    tracking_snapshots jsonb DEFAULT '[]'::jsonb NOT NULL,
    evidences jsonb DEFAULT '[]'::jsonb NOT NULL,
    operational_context_snapshot jsonb
);


--
-- Name: TABLE incident_reports; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON TABLE public.incident_reports IS 'Incident reports created during field operations (Epic 17). Records are never deleted (BR-58).';


--
-- Name: COLUMN incident_reports.affected_student_ids; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.incident_reports.affected_student_ids IS 'JSON array of student account UUIDs. Cross-context soft reference (ADR-02).';


--
-- Name: COLUMN incident_reports.last_tracker_snapshot; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.incident_reports.last_tracker_snapshot IS 'JSON snapshot of last tracker telemetry for LOST_STUDENT incidents (UC-EMG-01).';


--
-- Name: COLUMN incident_reports.is_offline_created; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.incident_reports.is_offline_created IS 'True when submitted from offline mode (FR-21, BR-85). Allows audit of sync delay.';


--
-- Name: COLUMN incident_reports.evidences; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.incident_reports.evidences IS 'Append-only evidence list for UC-INC-02 (BR-59). Stored as jsonb array on the report.';


--
-- Name: COLUMN incident_reports.operational_context_snapshot; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.incident_reports.operational_context_snapshot IS 'Immutable v1 operational search snapshot for LOST_STUDENT incidents. Vehicle GPS is explicitly distinct from student GPS.';


--
-- Name: media_face_matches; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.media_face_matches (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    media_id uuid NOT NULL,
    student_id uuid,
    student_display_name character varying(255),
    confidence numeric,
    bounding_box text,
    provider character varying(64) DEFAULT 'InsightFace'::character varying NOT NULL,
    provider_face_id character varying(255),
    match_status character varying(32) NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT media_face_matches_match_status_check CHECK (((match_status)::text = ANY (ARRAY[('MATCHED'::character varying)::text, ('UNKNOWN'::character varying)::text, ('LOW_CONFIDENCE'::character varying)::text])))
);


--
-- Name: notification_recipients; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.notification_recipients (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    notification_id uuid NOT NULL,
    account_id uuid NOT NULL,
    delivery_status character varying(20) DEFAULT 'DELIVERED'::character varying NOT NULL,
    read_at timestamp with time zone,
    delivered_at timestamp with time zone,
    created_at timestamp with time zone DEFAULT now() NOT NULL
);


--
-- Name: notifications; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.notifications (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    type character varying(40) NOT NULL,
    priority character varying(20) NOT NULL,
    category character varying(20) NOT NULL,
    title character varying(200) NOT NULL,
    body text NOT NULL,
    reference_id uuid,
    reference_type character varying(40),
    payload jsonb DEFAULT '{}'::jsonb NOT NULL,
    source_event character varying(80),
    created_at timestamp with time zone DEFAULT now() NOT NULL
);


--
-- Name: operation_checkpoint_events; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.operation_checkpoint_events (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    journey_id uuid NOT NULL,
    checkpoint_id uuid NOT NULL,
    telemetry_event_id uuid,
    actor_account_id uuid,
    event_type character varying(40) NOT NULL,
    source character varying(20) NOT NULL,
    idempotency_key character varying(120),
    occurred_at timestamp with time zone NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    manual_reason text,
    CONSTRAINT ck_checkpoint_event_manual_reason CHECK ((((source)::text <> 'GUIDE_MANUAL'::text) OR ((manual_reason IS NOT NULL) AND (btrim(manual_reason) <> ''::text)))),
    CONSTRAINT ck_checkpoint_event_source CHECK (((source)::text = ANY (ARRAY[('GUIDE'::character varying)::text, ('GUIDE_MANUAL'::character varying)::text, ('GEOFENCE'::character varying)::text, ('SYSTEM'::character varying)::text]))),
    CONSTRAINT ck_checkpoint_event_type CHECK (((event_type)::text = ANY ((ARRAY['ARRIVAL'::character varying, 'DEPARTURE'::character varying, 'ACTIVITY_DONE'::character varying])::text[])))
);


--
-- Name: operation_checkpoints; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.operation_checkpoints (
    id uuid NOT NULL,
    operation_plan_id uuid NOT NULL,
    sort_order integer DEFAULT 0 NOT NULL,
    kind character varying(20) DEFAULT 'NORMAL'::character varying NOT NULL,
    activity_id uuid,
    name character varying(200) NOT NULL,
    description text,
    planned_start timestamp with time zone,
    latitude double precision,
    longitude double precision,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    meal_allergy_confirmed_at timestamp with time zone,
    meal_allergy_confirmed_by uuid,
    destination_id uuid,
    CONSTRAINT ck_operation_checkpoints_kind CHECK (((kind)::text = ANY (ARRAY[('NORMAL'::character varying)::text, ('PICKUP'::character varying)::text, ('DROPOFF'::character varying)::text, ('MEAL'::character varying)::text])))
);


--
-- Name: COLUMN operation_checkpoints.meal_allergy_confirmed_at; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.operation_checkpoints.meal_allergy_confirmed_at IS 'G17: when operator confirmed food-allergy check for this MEAL stop';


--
-- Name: COLUMN operation_checkpoints.meal_allergy_confirmed_by; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.operation_checkpoints.meal_allergy_confirmed_by IS 'Account id of the actor who confirmed G17 for this MEAL stop';


--
-- Name: COLUMN operation_checkpoints.destination_id; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.operation_checkpoints.destination_id IS 'Destination this stop belongs to. Set from catalog activity on seed, or explicitly for free-form operator-added stops.';


--
-- Name: operation_plan_items; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.operation_plan_items (
    id uuid NOT NULL,
    operation_plan_id uuid NOT NULL,
    item_kind character varying(20) NOT NULL,
    anchor_checkpoint_id uuid,
    activity_id uuid,
    required boolean DEFAULT false NOT NULL,
    title character varying(200) NOT NULL,
    planned_start timestamp with time zone,
    planned_end timestamp with time zone,
    sort_order integer DEFAULT 0 NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    operation_vehicle_id uuid,
    attendance_config jsonb DEFAULT '{}'::jsonb NOT NULL,
    livestream_config jsonb DEFAULT '{}'::jsonb NOT NULL,
    vehicle_inspection_config jsonb DEFAULT '{}'::jsonb NOT NULL,
    actual_headcount_config jsonb DEFAULT '{}'::jsonb NOT NULL,
    CONSTRAINT operation_plan_items_kind_chk CHECK (((item_kind)::text = ANY (ARRAY[('ATTENDANCE'::character varying)::text, ('LIVESTREAM'::character varying)::text, ('VEHICLE_INSPECTION'::character varying)::text, ('ACTUAL_HEADCOUNT'::character varying)::text])))
);


--
-- Name: TABLE operation_plan_items; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON TABLE public.operation_plan_items IS 'Plan-level operational items under itinerary spine: required boarding ATTENDANCE per transfer leg; optional LIVESTREAM under activity';


--
-- Name: COLUMN operation_plan_items.item_kind; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.operation_plan_items.item_kind IS 'ATTENDANCE, LIVESTREAM, or VEHICLE_INSPECTION (required per vehicle at PICKUP before boarding).';


--
-- Name: COLUMN operation_plan_items.operation_vehicle_id; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.operation_plan_items.operation_vehicle_id IS 'Publishing vehicle for LIVESTREAM; null for per-vehicle ATTENDANCE items';


--
-- Name: COLUMN operation_plan_items.attendance_config; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.operation_plan_items.attendance_config IS 'ATTENDANCE-only JSON: perVehicle, legType, attendanceMode, faceRecognitionRequired';


--
-- Name: COLUMN operation_plan_items.livestream_config; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.operation_plan_items.livestream_config IS 'LIVESTREAM-only JSON: audienceScope, audienceVehicleIds';


--
-- Name: COLUMN operation_plan_items.vehicle_inspection_config; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.operation_plan_items.vehicle_inspection_config IS 'VEHICLE_INSPECTION-only JSON: perVehicle, actorRole, guideVisibility, checklist, confirmations';


--
-- Name: COLUMN operation_plan_items.actual_headcount_config; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.operation_plan_items.actual_headcount_config IS 'ACTUAL_HEADCOUNT JSON: perVehicle, actorRole, purpose, includeStudents/Teachers/Parents, requiresSignedPhoto, confirmations';


--
-- Name: operation_plans; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.operation_plans (
    id uuid NOT NULL,
    booking_id uuid NOT NULL,
    booking_version_id uuid,
    created_at timestamp(6) with time zone NOT NULL,
    status character varying(40) NOT NULL,
    updated_at timestamp(6) with time zone NOT NULL,
    planned_date date,
    roster_locked_at timestamp with time zone,
    lead_operator_staff_profile_id uuid,
    tracking_policy jsonb,
    prep_tasks jsonb DEFAULT '[]'::jsonb NOT NULL,
    staff jsonb DEFAULT '[]'::jsonb NOT NULL,
    insurance_documents jsonb DEFAULT '[]'::jsonb NOT NULL,
    school_roster_confirmed_at timestamp with time zone,
    school_roster_confirmed_by uuid,
    school_roster_confirmation_channel character varying(32),
    school_roster_confirmation_note text,
    parent_consent_package jsonb DEFAULT '{}'::jsonb NOT NULL,
    pretrip_checklist_confirmed_at timestamp with time zone,
    pretrip_checklist_confirmed_by uuid,
    CONSTRAINT operation_plans_status_check CHECK (((status)::text = ANY (ARRAY[('PENDING_PLANNING'::character varying)::text, ('PLANNING'::character varying)::text, ('IN_REVIEW'::character varying)::text, ('APPROVED'::character varying)::text, ('READY'::character varying)::text, ('IN_PROGRESS'::character varying)::text, ('COMPLETED'::character varying)::text, ('CANCELLED'::character varying)::text])))
);


--
-- Name: COLUMN operation_plans.school_roster_confirmed_at; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.operation_plans.school_roster_confirmed_at IS 'BR-55: when final student count was confirmed (School Rep online or Ops phone proxy)';


--
-- Name: COLUMN operation_plans.school_roster_confirmation_channel; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.operation_plans.school_roster_confirmation_channel IS 'SCHOOL_ONLINE | PHONE_PROXY';


--
-- Name: COLUMN operation_plans.parent_consent_package; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.operation_plans.parent_consent_package IS 'Versioned notice snapshot, scope definitions and deadline for parent consent.';


--
-- Name: COLUMN operation_plans.pretrip_checklist_confirmed_at; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.operation_plans.pretrip_checklist_confirmed_at IS 'Mobile pre-trip checklist confirmation timestamp before itinerary tracking starts.';


--
-- Name: COLUMN operation_plans.pretrip_checklist_confirmed_by; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.operation_plans.pretrip_checklist_confirmed_by IS 'Account that confirmed the mobile pre-trip checklist.';


--
-- Name: operation_vehicle_rosters; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.operation_vehicle_rosters (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    operation_plan_id uuid NOT NULL,
    operation_vehicle_id uuid NOT NULL,
    roster_student_id uuid NOT NULL,
    assigned_by_account_id uuid,
    active boolean DEFAULT true NOT NULL,
    assigned_at timestamp with time zone DEFAULT now() NOT NULL,
    unassigned_at timestamp with time zone,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL
);


--
-- Name: operation_vehicles; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.operation_vehicles (
    id uuid NOT NULL,
    operation_plan_id uuid NOT NULL,
    vehicle_type character varying(100) NOT NULL,
    seat_capacity integer,
    plate_number character varying(20),
    driver_name character varying(150),
    driver_phone character varying(20),
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    tour_guide_profile_id uuid,
    external_label character varying(80)
);


--
-- Name: COLUMN operation_vehicles.tour_guide_profile_id; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.operation_vehicles.tour_guide_profile_id IS 'HDV phụ trách xe (user_profiles.id, role_type=TOUR_GUIDE).';


--
-- Name: COLUMN operation_vehicles.external_label; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.operation_vehicles.external_label IS 'School bus label from roster import (Xe số N); distinct from plate_number / registry link';


--
-- Name: parent_invitations; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.parent_invitations (
    id uuid NOT NULL,
    account_id uuid NOT NULL,
    parent_profile_id uuid NOT NULL,
    operation_plan_id uuid NOT NULL,
    invite_kind character varying(20) DEFAULT 'GUARDIAN'::character varying NOT NULL,
    token_hash character varying(128) NOT NULL,
    status character varying(32) NOT NULL,
    expires_at timestamp with time zone NOT NULL,
    used_at timestamp with time zone,
    revoked_at timestamp with time zone,
    invited_by_account_id uuid NOT NULL,
    last_sent_at timestamp with time zone NOT NULL,
    send_count integer DEFAULT 1 NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT parent_invitations_kind_chk CHECK (((invite_kind)::text = ANY (ARRAY[('GUARDIAN'::character varying)::text, ('FIELD_ADULT'::character varying)::text]))),
    CONSTRAINT parent_invitations_status_chk CHECK (((status)::text = ANY (ARRAY[('PENDING'::character varying)::text, ('ACCEPTED'::character varying)::text, ('EXPIRED'::character varying)::text, ('REVOKED'::character varying)::text])))
);


--
-- Name: parent_links; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.parent_links (
    id uuid NOT NULL,
    link_type character varying(20) NOT NULL,
    parent_profile_id uuid,
    parent_user_id uuid,
    student_id uuid,
    roster_student_id uuid,
    operation_plan_id uuid,
    school_id uuid,
    status character varying(32),
    link_status character varying(20),
    student_display_name character varying(150),
    guardian_name character varying(160),
    relationship character varying(80),
    contact_phone character varying(40),
    note text,
    linked_at timestamp with time zone,
    expires_at timestamp with time zone,
    revoked_at timestamp with time zone,
    revoked_reason text,
    verified_by_system boolean,
    attrs jsonb DEFAULT '{}'::jsonb NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    roster_accompanying_id uuid,
    CONSTRAINT ck_parent_links_type CHECK (((link_type)::text = ANY (ARRAY[('CHILD'::character varying)::text, ('TRIP'::character varying)::text])))
);


--
-- Name: COLUMN parent_links.roster_accompanying_id; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.parent_links.roster_accompanying_id IS 'PH đi cùng đoàn (booking_roster_accompanying.id), link_type=TRIP.';


--
-- Name: roles; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.roles (
    id uuid NOT NULL,
    code character varying(100) NOT NULL,
    name character varying(150) NOT NULL,
    description character varying(500),
    is_system_role boolean DEFAULT true NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    permissions jsonb DEFAULT '[]'::jsonb NOT NULL
);


--
-- Name: roster_import_batches; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.roster_import_batches (
    id uuid NOT NULL,
    booking_id uuid NOT NULL,
    school_id uuid NOT NULL,
    uploaded_by_account_id uuid,
    file_name character varying(255) NOT NULL,
    file_hash character varying(128) NOT NULL,
    status character varying(32) NOT NULL,
    total_rows integer DEFAULT 0 NOT NULL,
    success_rows integer DEFAULT 0 NOT NULL,
    failed_rows integer DEFAULT 0 NOT NULL,
    failure_code character varying(80),
    retention_expires_at timestamp with time zone NOT NULL,
    anonymized_at timestamp with time zone,
    started_at timestamp with time zone DEFAULT now() NOT NULL,
    completed_at timestamp with time zone,
    CONSTRAINT chk_roster_import_batches_status CHECK (((status)::text = ANY (ARRAY[('STARTED'::character varying)::text, ('SUCCESS'::character varying)::text, ('PARTIAL_SUCCESS'::character varying)::text, ('FAILED'::character varying)::text, ('REJECTED'::character varying)::text, ('ANONYMIZED'::character varying)::text])))
);


--
-- Name: roster_student_medical; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.roster_student_medical (
    roster_student_id uuid NOT NULL,
    has_medical_condition boolean DEFAULT false NOT NULL,
    severity character varying(16) DEFAULT 'NONE'::character varying NOT NULL,
    food_allergies_encrypted character varying(1000),
    other_allergies_encrypted character varying(1000),
    chronic_conditions_encrypted character varying(1000),
    medications_encrypted character varying(1000),
    dietary_restrictions_encrypted character varying(1000),
    emergency_note_encrypted character varying(1000),
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_by uuid,
    CONSTRAINT roster_student_medical_severity_chk CHECK (((severity)::text = ANY (ARRAY[('NONE'::character varying)::text, ('LOW'::character varying)::text, ('MEDIUM'::character varying)::text, ('CRITICAL'::character varying)::text])))
);


--
-- Name: TABLE roster_student_medical; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON TABLE public.roster_student_medical IS '1:1 medical profile for roster student; AES fields mirror roster PII pattern; G17 CRITICAL food allergy';


--
-- Name: school_representative_registration_requests; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.school_representative_registration_requests (
    id uuid NOT NULL,
    created_at timestamp(6) with time zone NOT NULL,
    status character varying(50) NOT NULL,
    updated_at timestamp(6) with time zone NOT NULL,
    version bigint NOT NULL,
    account_id uuid NOT NULL,
    profile_id uuid NOT NULL,
    school_id uuid NOT NULL,
    CONSTRAINT school_representative_registration_requests_status_check CHECK (((status)::text = ANY (ARRAY['PENDING_PHONE_VERIFICATION'::text, 'APPROVED'::text])))
);


--
-- Name: schools; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.schools (
    id uuid NOT NULL,
    address_line character varying(500) NOT NULL,
    created_at timestamp(6) with time zone NOT NULL,
    email character varying(255),
    name character varying(255) NOT NULL,
    phone character varying(30) NOT NULL,
    status character varying(50) NOT NULL,
    updated_at timestamp(6) with time zone NOT NULL,
    website_url character varying(500),
    school_code character varying(64),
    latitude double precision,
    longitude double precision,
    CONSTRAINT schools_status_check CHECK (((status)::text = ANY (ARRAY[('PENDING_VERIFICATION'::character varying)::text, ('ACTIVE'::character varying)::text, ('SUSPENDED'::character varying)::text, ('INACTIVE'::character varying)::text, ('MERGED_DUPLICATE'::character varying)::text])))
);


--
-- Name: system_policies; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.system_policies (
    id uuid NOT NULL,
    category character varying(80) NOT NULL,
    code character varying(80) NOT NULL,
    created_at timestamp(6) with time zone NOT NULL,
    description character varying(500),
    name character varying(150) NOT NULL,
    updated_at timestamp(6) with time zone NOT NULL,
    updated_by uuid,
    value_text character varying(500) NOT NULL,
    value_jsonb jsonb
);


--
-- Name: telemetry_events; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.telemetry_events (
    id uuid NOT NULL,
    accuracy_meters numeric(38,2),
    battery_level integer,
    event_id uuid,
    ingestion_source character varying(10) NOT NULL,
    latitude numeric(9,6),
    longitude numeric(9,6),
    received_at timestamp(6) with time zone NOT NULL,
    recorded_at timestamp(6) with time zone NOT NULL,
    source_type character varying(20) NOT NULL,
    event_type character varying(20) DEFAULT 'POSITION'::character varying NOT NULL,
    filtered_latitude numeric(9,6),
    filtered_longitude numeric(9,6),
    quality_status character varying(30) DEFAULT 'UNPROCESSED'::character varying NOT NULL,
    processed_at timestamp with time zone,
    tour_guide_id uuid,
    operation_plan_id uuid,
    operation_vehicle_id uuid,
    CONSTRAINT ck_telemetry_event_type CHECK (((event_type)::text = ANY (ARRAY[('POSITION'::character varying)::text, ('HEARTBEAT'::character varying)::text]))),
    CONSTRAINT ck_telemetry_position_coordinates CHECK ((((event_type)::text <> 'POSITION'::text) OR ((latitude IS NOT NULL) AND (longitude IS NOT NULL)))),
    CONSTRAINT ck_telemetry_quality_status CHECK (((quality_status)::text = ANY (ARRAY[('UNPROCESSED'::character varying)::text, ('ACCEPTED'::character varying)::text, ('DEGRADED'::character varying)::text, ('OUTLIER'::character varying)::text]))),
    CONSTRAINT telemetry_events_ingestion_source_check CHECK (((ingestion_source)::text = ('REST'::character varying)::text)),
    CONSTRAINT telemetry_events_source_type_check CHECK (((source_type)::text = ANY (ARRAY[('GPS'::character varying)::text, ('LBS'::character varying)::text])))
);


--
-- Name: tour_cancellations; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.tour_cancellations (
    id uuid NOT NULL,
    booking_id uuid NOT NULL,
    operation_plan_id uuid,
    contract_id uuid,
    status character varying(24) DEFAULT 'REQUESTED'::character varying NOT NULL,
    grounds character varying(32) DEFAULT 'SCHOOL'::character varying NOT NULL,
    days_until_tour integer,
    policy_band character varying(16),
    policy_snapshot jsonb DEFAULT '{}'::jsonb NOT NULL,
    deposit_amount numeric(14,2),
    amount_paid numeric(14,2),
    fixed_fee numeric(14,2) DEFAULT 0 NOT NULL,
    non_refundable_cost numeric(14,2) DEFAULT 0 NOT NULL,
    suggested_refund numeric(14,2),
    actual_refund numeric(14,2),
    reason character varying(3000),
    requested_by character varying(255),
    request_channel character varying(40),
    requested_by_account_id uuid,
    executed_by_account_id uuid,
    rejected_by_account_id uuid,
    rejection_reason character varying(2000),
    executed_at timestamp with time zone,
    rejected_at timestamp with time zone,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL
);


--
-- Name: tour_closing_checklists; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.tour_closing_checklists (
    id uuid NOT NULL,
    operation_plan_id uuid NOT NULL,
    status character varying(32) DEFAULT 'IN_PROGRESS'::character varying NOT NULL,
    gates jsonb DEFAULT '{}'::jsonb NOT NULL,
    report_snapshot jsonb,
    feedbacks jsonb DEFAULT '[]'::jsonb NOT NULL,
    completed_at timestamp with time zone,
    completed_by uuid,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT tour_closing_checklists_status_chk CHECK (((status)::text = ANY (ARRAY[('IN_PROGRESS'::character varying)::text, ('READY_TO_COMPLETE'::character varying)::text, ('COMPLETED'::character varying)::text, ('REJECTED'::character varying)::text])))
);


--
-- Name: TABLE tour_closing_checklists; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON TABLE public.tour_closing_checklists IS 'WF5 Phase A end-tour checklist; gates JSON is orchestration state, source of truth stays in attendance/trackers/incidents';


--
-- Name: COLUMN tour_closing_checklists.gates; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.tour_closing_checklists.gates IS 'JSON keys: finalAttendance, handover, devices, incidents, report. Hard ready-gates exclude report (BR-105 report after COMPLETED)';


--
-- Name: COLUMN tour_closing_checklists.report_snapshot; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.tour_closing_checklists.report_snapshot IS 'Phase C — generated after plan COMPLETED; unused in Phase A';


--
-- Name: COLUMN tour_closing_checklists.feedbacks; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.tour_closing_checklists.feedbacks IS 'Phase C — SchoolRep/Parent feedback array; unused in Phase A';


--
-- Name: tour_guide_code_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.tour_guide_code_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: tour_media; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.tour_media (
    id uuid NOT NULL,
    activity_id uuid,
    caption character varying(500),
    captured_at timestamp(6) with time zone,
    checkpoint_id uuid,
    created_at timestamp(6) with time zone NOT NULL,
    document_metadata_id uuid NOT NULL,
    face_processing_error character varying(500),
    face_processing_status character varying(32) NOT NULL,
    media_type character varying(16) NOT NULL,
    rejection_reason character varying(500),
    reviewed_at timestamp(6) with time zone,
    reviewed_by_account_id uuid,
    status character varying(32) NOT NULL,
    tour_id uuid NOT NULL,
    updated_at timestamp(6) with time zone NOT NULL,
    uploader_account_id uuid NOT NULL,
    uploader_role character varying(64) NOT NULL,
    face_matches jsonb DEFAULT '[]'::jsonb NOT NULL,
    operation_vehicle_id uuid,
    group_id uuid,
    interactions jsonb DEFAULT jsonb_build_object('likes', '[]'::jsonb, 'comments', '[]'::jsonb) NOT NULL,
    incident_id uuid,
    CONSTRAINT tour_media_face_processing_status_check CHECK (((face_processing_status)::text = ANY (ARRAY[('NOT_REQUIRED'::character varying)::text, ('PROCESSING'::character varying)::text, ('COMPLETED'::character varying)::text, ('FAILED'::character varying)::text]))),
    CONSTRAINT tour_media_media_type_check CHECK (((media_type)::text = ANY (ARRAY[('IMAGE'::character varying)::text, ('VIDEO'::character varying)::text]))),
    CONSTRAINT tour_media_status_check CHECK (((status)::text = ANY (ARRAY[('PENDING_REVIEW'::character varying)::text, ('APPROVED'::character varying)::text, ('REJECTED'::character varying)::text, ('HIDDEN'::character varying)::text, ('DELETED'::character varying)::text])))
);


--
-- Name: COLUMN tour_media.operation_vehicle_id; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.tour_media.operation_vehicle_id IS 'Xe vận hành (operation_vehicles.id). Thay thế group_id legacy.';


--
-- Name: tour_package_images; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.tour_package_images (
    id uuid NOT NULL,
    tour_package_id uuid NOT NULL,
    document_metadata_id uuid NOT NULL,
    caption character varying(500),
    sort_order integer DEFAULT 0 NOT NULL,
    is_cover boolean DEFAULT false NOT NULL,
    created_by_account_id uuid NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL
);


--
-- Name: tour_package_itinerary_item; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.tour_package_itinerary_item (
    id uuid NOT NULL,
    created_at timestamp(6) with time zone NOT NULL,
    updated_at timestamp(6) with time zone NOT NULL,
    activity_id uuid,
    tour_package_id uuid NOT NULL,
    kind character varying(20) DEFAULT 'NORMAL'::character varying NOT NULL,
    title character varying(200),
    description text,
    sort_order integer DEFAULT 0 NOT NULL,
    day_no integer DEFAULT 1 NOT NULL,
    time_of_day time without time zone NOT NULL,
    CONSTRAINT ck_tour_package_itinerary_item_activity_by_kind CHECK (((((kind)::text = 'NORMAL'::text) AND (activity_id IS NOT NULL)) OR (((kind)::text = ANY (ARRAY[('PICKUP'::character varying)::text, ('DROPOFF'::character varying)::text])) AND (activity_id IS NULL)))),
    CONSTRAINT ck_tour_package_itinerary_item_day_no CHECK ((day_no >= 1)),
    CONSTRAINT ck_tour_package_itinerary_item_kind CHECK (((kind)::text = ANY (ARRAY[('NORMAL'::character varying)::text, ('PICKUP'::character varying)::text, ('DROPOFF'::character varying)::text])))
);


--
-- Name: COLUMN tour_package_itinerary_item.day_no; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.tour_package_itinerary_item.day_no IS 'Ngày thứ N trong gói (1-based). Kết hợp desired_tour_date khi materialize booking.';


--
-- Name: COLUMN tour_package_itinerary_item.time_of_day; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.tour_package_itinerary_item.time_of_day IS 'Giờ trong ngày (không kèm ngày lịch). Timezone VN khi materialize.';


--
-- Name: tour_packages; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.tour_packages (
    id uuid NOT NULL,
    base_price numeric(14,2),
    created_at timestamp(6) with time zone NOT NULL,
    created_by_staff_profile_id uuid NOT NULL,
    description text,
    duration_days integer,
    max_capacity integer,
    min_capacity integer,
    name character varying(200) NOT NULL,
    status character varying(20) NOT NULL,
    target_grade character varying(100),
    updated_at timestamp(6) with time zone NOT NULL,
    updated_by_staff_profile_id uuid,
    tags text[] DEFAULT '{}'::text[] NOT NULL,
    name_i18n jsonb DEFAULT '{}'::jsonb,
    target_grade_i18n jsonb DEFAULT '{}'::jsonb,
    description_i18n jsonb DEFAULT '{}'::jsonb,
    CONSTRAINT tour_packages_status_check CHECK (((status)::text = ANY (ARRAY[('DRAFT'::character varying)::text, ('PUBLISHED'::character varying)::text, ('ARCHIVED'::character varying)::text, ('DEACTIVATED'::character varying)::text])))
);


--
-- Name: tour_settlements; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.tour_settlements (
    id uuid NOT NULL,
    operation_plan_id uuid NOT NULL,
    booking_id uuid NOT NULL,
    contract_id uuid,
    contracted jsonb DEFAULT '{}'::jsonb NOT NULL,
    actual jsonb DEFAULT '{}'::jsonb NOT NULL,
    billed jsonb DEFAULT '{}'::jsonb NOT NULL,
    status character varying(24) DEFAULT 'DRAFT'::character varying NOT NULL,
    outcome character varying(32) DEFAULT 'PENDING'::character varying NOT NULL,
    note character varying(3000),
    confirmed_by uuid,
    confirmed_at timestamp with time zone,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    appendix_html text
);


--
-- Name: tracking_alerts; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.tracking_alerts (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    operation_plan_id uuid NOT NULL,
    alert_type character varying(40) NOT NULL,
    severity character varying(20) NOT NULL,
    status character varying(20) DEFAULT 'OPEN'::character varying NOT NULL,
    dedupe_key character varying(240) NOT NULL,
    title character varying(200) NOT NULL,
    message character varying(1000) NOT NULL,
    evidence jsonb DEFAULT '{}'::jsonb NOT NULL,
    first_occurred_at timestamp with time zone NOT NULL,
    last_occurred_at timestamp with time zone NOT NULL,
    acknowledged_by_account_id uuid,
    acknowledged_at timestamp with time zone,
    resolved_by_account_id uuid,
    resolved_at timestamp with time zone,
    resolution_note character varying(1000),
    escalation_level integer DEFAULT 0 NOT NULL,
    next_escalation_at timestamp with time zone,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    tour_guide_id uuid,
    CONSTRAINT ck_tracking_alert_severity CHECK (((severity)::text = ANY (ARRAY[('INFO'::character varying)::text, ('WARNING'::character varying)::text, ('CRITICAL'::character varying)::text]))),
    CONSTRAINT ck_tracking_alert_status CHECK (((status)::text = ANY (ARRAY[('OPEN'::character varying)::text, ('ACKNOWLEDGED'::character varying)::text, ('RESOLVED'::character varying)::text, ('SUPPRESSED'::character varying)::text]))),
    CONSTRAINT ck_tracking_alert_type CHECK (((alert_type)::text = ANY ((ARRAY['LOW_BATTERY'::character varying, 'GPS_SIGNAL_LOST'::character varying, 'GPS_GAP_OVERRIDE'::character varying, 'GEOFENCE_ENTER'::character varying, 'GEOFENCE_EXIT'::character varying])::text[])))
);


--
-- Name: trip_field_grants; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.trip_field_grants (
    id uuid NOT NULL,
    account_id uuid NOT NULL,
    operation_plan_id uuid NOT NULL,
    accompanying_id uuid NOT NULL,
    participant_role character varying(40) NOT NULL,
    operation_vehicle_id uuid,
    vehicle_scope character varying(20) NOT NULL,
    capabilities jsonb NOT NULL,
    status character varying(20) NOT NULL,
    starts_at timestamp with time zone DEFAULT now() NOT NULL,
    expires_at timestamp with time zone NOT NULL,
    invitation_id uuid,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT trip_field_grants_scope_chk CHECK (((vehicle_scope)::text = ANY (ARRAY[('ASSIGNED_VEHICLE'::character varying)::text, ('ALL_PLAN'::character varying)::text]))),
    CONSTRAINT trip_field_grants_status_chk CHECK (((status)::text = ANY (ARRAY[('ACTIVE'::character varying)::text, ('EXPIRED'::character varying)::text, ('REVOKED'::character varying)::text])))
);


--
-- Name: user_profiles; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.user_profiles (
    id uuid NOT NULL,
    account_id uuid,
    role_type character varying(40) NOT NULL,
    school_id uuid,
    contact_email character varying(254),
    contact_phone character varying(20),
    department character varying(150),
    full_name character varying(150),
    position_title character varying(150),
    participation_reason character varying(1000),
    created_by_account_id uuid,
    guide_code character varying(20),
    license_url character varying(500),
    status character varying(20),
    attrs jsonb DEFAULT '{}'::jsonb NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    last_assigned_at timestamp with time zone
);


--
-- Name: COLUMN user_profiles.last_assigned_at; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.user_profiles.last_assigned_at IS 'Timestamp when this Sales Staff was last assigned a booking. Used as tiebreaker in round-robin.';


--
-- Name: vehicle_journeys; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.vehicle_journeys (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    operation_plan_id uuid NOT NULL,
    operation_vehicle_id uuid NOT NULL,
    service_date date NOT NULL,
    status character varying(30) DEFAULT 'READY'::character varying NOT NULL,
    departed_at timestamp with time zone,
    arrived_at timestamp with time zone,
    completed_at timestamp with time zone,
    started_by_account_id uuid,
    completed_by_account_id uuid,
    version bigint DEFAULT 0 NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT ck_vehicle_journey_status CHECK (((status)::text = ANY (ARRAY[('READY'::character varying)::text, ('BOARDING'::character varying)::text, ('IN_TRANSIT'::character varying)::text, ('AT_CHECKPOINT'::character varying)::text, ('ARRIVED'::character varying)::text, ('COMPLETED'::character varying)::text, ('CANCELLED'::character varying)::text])))
);


--
-- Name: account_roles account_roles_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.account_roles
    ADD CONSTRAINT account_roles_pkey PRIMARY KEY (account_id, role_id);


--
-- Name: accounts accounts_phone_number_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.accounts
    ADD CONSTRAINT accounts_phone_number_key UNIQUE (phone_number);


--
-- Name: accounts accounts_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.accounts
    ADD CONSTRAINT accounts_pkey PRIMARY KEY (id);


--
-- Name: activity_templates activity_templates_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.activity_templates
    ADD CONSTRAINT activity_templates_pkey PRIMARY KEY (id);


--
-- Name: ai_conversation ai_conversation_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_conversation
    ADD CONSTRAINT ai_conversation_pkey PRIMARY KEY (id);


--
-- Name: ai_knowledge_chunk ai_knowledge_chunk_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_knowledge_chunk
    ADD CONSTRAINT ai_knowledge_chunk_pkey PRIMARY KEY (id);


--
-- Name: ai_message ai_message_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_message
    ADD CONSTRAINT ai_message_pkey PRIMARY KEY (id);


--
-- Name: attendance_records attendance_records_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.attendance_records
    ADD CONSTRAINT attendance_records_pkey PRIMARY KEY (id);


--
-- Name: attendance_sessions attendance_sessions_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.attendance_sessions
    ADD CONSTRAINT attendance_sessions_pkey PRIMARY KEY (id);


--
-- Name: audit_logs audit_logs_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.audit_logs
    ADD CONSTRAINT audit_logs_pkey PRIMARY KEY (id);


--
-- Name: authorization_records authorization_records_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.authorization_records
    ADD CONSTRAINT authorization_records_pkey PRIMARY KEY (id);


--
-- Name: blog_posts blog_posts_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.blog_posts
    ADD CONSTRAINT blog_posts_pkey PRIMARY KEY (id);


--
-- Name: booking_roster_accompanying booking_roster_accompanying_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.booking_roster_accompanying
    ADD CONSTRAINT booking_roster_accompanying_pkey PRIMARY KEY (id);


--
-- Name: booking_roster_students booking_roster_students_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.booking_roster_students
    ADD CONSTRAINT booking_roster_students_pkey PRIMARY KEY (id);


--
-- Name: booking_versions booking_versions_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.booking_versions
    ADD CONSTRAINT booking_versions_pkey PRIMARY KEY (id);


--
-- Name: bookings bookings_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.bookings
    ADD CONSTRAINT bookings_pkey PRIMARY KEY (id);


--
-- Name: face_embedding ck_face_embedding_status; Type: CHECK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE public.face_embedding
    ADD CONSTRAINT ck_face_embedding_status CHECK (((status)::text = ANY (ARRAY[('ACTIVE'::character varying)::text, ('REVOKED'::character varying)::text, ('DELETED'::character varying)::text]))) NOT VALID;


--
-- Name: contract_templates contract_templates_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.contract_templates
    ADD CONSTRAINT contract_templates_pkey PRIMARY KEY (id);


--
-- Name: contracts contracts_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.contracts
    ADD CONSTRAINT contracts_pkey PRIMARY KEY (id);


--
-- Name: data_anonymization_requests data_anonymization_requests_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.data_anonymization_requests
    ADD CONSTRAINT data_anonymization_requests_pkey PRIMARY KEY (id);


--
-- Name: destinations destinations_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.destinations
    ADD CONSTRAINT destinations_pkey PRIMARY KEY (id);


--
-- Name: device_tokens device_tokens_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.device_tokens
    ADD CONSTRAINT device_tokens_pkey PRIMARY KEY (id);


--
-- Name: document_metadata document_metadata_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.document_metadata
    ADD CONSTRAINT document_metadata_pkey PRIMARY KEY (id);


--
-- Name: face_embedding face_embedding_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.face_embedding
    ADD CONSTRAINT face_embedding_pkey PRIMARY KEY (id);


--
-- Name: incident_reports incident_reports_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.incident_reports
    ADD CONSTRAINT incident_reports_pkey PRIMARY KEY (id);


--
-- Name: media_face_matches media_face_matches_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.media_face_matches
    ADD CONSTRAINT media_face_matches_pkey PRIMARY KEY (id);


--
-- Name: notification_recipients notification_recipients_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.notification_recipients
    ADD CONSTRAINT notification_recipients_pkey PRIMARY KEY (id);


--
-- Name: notifications notifications_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.notifications
    ADD CONSTRAINT notifications_pkey PRIMARY KEY (id);


--
-- Name: operation_checkpoint_events operation_checkpoint_events_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.operation_checkpoint_events
    ADD CONSTRAINT operation_checkpoint_events_pkey PRIMARY KEY (id);


--
-- Name: operation_checkpoints operation_checkpoints_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.operation_checkpoints
    ADD CONSTRAINT operation_checkpoints_pkey PRIMARY KEY (id);


--
-- Name: operation_plan_items operation_plan_items_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.operation_plan_items
    ADD CONSTRAINT operation_plan_items_pkey PRIMARY KEY (id);


--
-- Name: operation_plans operation_plans_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.operation_plans
    ADD CONSTRAINT operation_plans_pkey PRIMARY KEY (id);


--
-- Name: operation_vehicle_rosters operation_vehicle_rosters_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.operation_vehicle_rosters
    ADD CONSTRAINT operation_vehicle_rosters_pkey PRIMARY KEY (id);


--
-- Name: operation_vehicles operation_vehicles_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.operation_vehicles
    ADD CONSTRAINT operation_vehicles_pkey PRIMARY KEY (id);


--
-- Name: parent_invitations parent_invitations_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.parent_invitations
    ADD CONSTRAINT parent_invitations_pkey PRIMARY KEY (id);


--
-- Name: parent_links parent_links_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.parent_links
    ADD CONSTRAINT parent_links_pkey PRIMARY KEY (id);


--
-- Name: booking_transfer_histories pk_booking_transfer_histories; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.booking_transfer_histories
    ADD CONSTRAINT pk_booking_transfer_histories PRIMARY KEY (id);


--
-- Name: roles roles_code_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.roles
    ADD CONSTRAINT roles_code_key UNIQUE (code);


--
-- Name: roles roles_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.roles
    ADD CONSTRAINT roles_pkey PRIMARY KEY (id);


--
-- Name: roster_import_batches roster_import_batches_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.roster_import_batches
    ADD CONSTRAINT roster_import_batches_pkey PRIMARY KEY (id);


--
-- Name: roster_student_medical roster_student_medical_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.roster_student_medical
    ADD CONSTRAINT roster_student_medical_pkey PRIMARY KEY (roster_student_id);


--
-- Name: school_representative_registration_requests school_representative_registration_requests_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.school_representative_registration_requests
    ADD CONSTRAINT school_representative_registration_requests_pkey PRIMARY KEY (id);


--
-- Name: schools schools_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.schools
    ADD CONSTRAINT schools_pkey PRIMARY KEY (id);


--
-- Name: system_policies system_policies_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.system_policies
    ADD CONSTRAINT system_policies_pkey PRIMARY KEY (id);


--
-- Name: telemetry_events telemetry_events_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.telemetry_events
    ADD CONSTRAINT telemetry_events_pkey PRIMARY KEY (id);


--
-- Name: tour_cancellations tour_cancellations_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tour_cancellations
    ADD CONSTRAINT tour_cancellations_pkey PRIMARY KEY (id);


--
-- Name: tour_closing_checklists tour_closing_checklists_operation_plan_id_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tour_closing_checklists
    ADD CONSTRAINT tour_closing_checklists_operation_plan_id_key UNIQUE (operation_plan_id);


--
-- Name: tour_closing_checklists tour_closing_checklists_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tour_closing_checklists
    ADD CONSTRAINT tour_closing_checklists_pkey PRIMARY KEY (id);


--
-- Name: tour_media tour_media_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tour_media
    ADD CONSTRAINT tour_media_pkey PRIMARY KEY (id);


--
-- Name: tour_package_images tour_package_images_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tour_package_images
    ADD CONSTRAINT tour_package_images_pkey PRIMARY KEY (id);


--
-- Name: tour_package_itinerary_item tour_package_itinerary_item_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tour_package_itinerary_item
    ADD CONSTRAINT tour_package_itinerary_item_pkey PRIMARY KEY (id);


--
-- Name: tour_packages tour_packages_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tour_packages
    ADD CONSTRAINT tour_packages_pkey PRIMARY KEY (id);


--
-- Name: tour_settlements tour_settlements_operation_plan_id_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tour_settlements
    ADD CONSTRAINT tour_settlements_operation_plan_id_key UNIQUE (operation_plan_id);


--
-- Name: tour_settlements tour_settlements_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tour_settlements
    ADD CONSTRAINT tour_settlements_pkey PRIMARY KEY (id);


--
-- Name: tracking_alerts tracking_alerts_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tracking_alerts
    ADD CONSTRAINT tracking_alerts_pkey PRIMARY KEY (id);


--
-- Name: trip_field_grants trip_field_grants_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.trip_field_grants
    ADD CONSTRAINT trip_field_grants_pkey PRIMARY KEY (id);


--
-- Name: operation_plans uk9593dchdh4u4ks3xkssm7wxi1; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.operation_plans
    ADD CONSTRAINT uk9593dchdh4u4ks3xkssm7wxi1 UNIQUE (booking_id);


--
-- Name: system_policies uk9rdigplmq13424cldfgls5vuh; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.system_policies
    ADD CONSTRAINT uk9rdigplmq13424cldfgls5vuh UNIQUE (code);


--
-- Name: device_tokens uk_device_tokens_token; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.device_tokens
    ADD CONSTRAINT uk_device_tokens_token UNIQUE (token);


--
-- Name: notification_recipients uk_notification_recipient; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.notification_recipients
    ADD CONSTRAINT uk_notification_recipient UNIQUE (notification_id, account_id);


--
-- Name: ai_conversation ukc6bu39n7lmlefdqgmfh015vnv; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_conversation
    ADD CONSTRAINT ukc6bu39n7lmlefdqgmfh015vnv UNIQUE (session_id);


--
-- Name: blog_posts ukfmrqlsu8hgt4xyp3ewt66h287; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.blog_posts
    ADD CONSTRAINT ukfmrqlsu8hgt4xyp3ewt66h287 UNIQUE (slug);


--
-- Name: ai_knowledge_chunk ukpxio6w12sh9ypf2dt5g6pxlec; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_knowledge_chunk
    ADD CONSTRAINT ukpxio6w12sh9ypf2dt5g6pxlec UNIQUE (chunk_key);


--
-- Name: attendance_records uq_attendance_records_session_checkpoint_student_id; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.attendance_records
    ADD CONSTRAINT uq_attendance_records_session_checkpoint_student_id UNIQUE (session_id, checkpoint_id, student_id);


--
-- Name: user_profiles uq_user_profiles_account_role; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.user_profiles
    ADD CONSTRAINT uq_user_profiles_account_role UNIQUE (account_id, role_type);


--
-- Name: user_profiles user_profiles_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.user_profiles
    ADD CONSTRAINT user_profiles_pkey PRIMARY KEY (id);


--
-- Name: vehicle_journeys vehicle_journeys_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.vehicle_journeys
    ADD CONSTRAINT vehicle_journeys_pkey PRIMARY KEY (id);


--
-- Name: idx_accompanying_batch; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_accompanying_batch ON public.booking_roster_accompanying USING btree (import_batch_id);


--
-- Name: idx_accompanying_phone_hash; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_accompanying_phone_hash ON public.booking_roster_accompanying USING btree (phone_hash);


--
-- Name: idx_accompanying_plan; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_accompanying_plan ON public.booking_roster_accompanying USING btree (operation_plan_id);


--
-- Name: idx_accompanying_school; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_accompanying_school ON public.booking_roster_accompanying USING btree (school_id);


--
-- Name: idx_accompanying_vehicle; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_accompanying_vehicle ON public.booking_roster_accompanying USING btree (operation_vehicle_id);


--
-- Name: idx_accounts_email_lower; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX idx_accounts_email_lower ON public.accounts USING btree (lower((email)::text)) WHERE (email IS NOT NULL);


--
-- Name: idx_accounts_username; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX idx_accounts_username ON public.accounts USING btree (username);


--
-- Name: idx_ai_knowledge_chunk_document_metadata; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_ai_knowledge_chunk_document_metadata ON public.ai_knowledge_chunk USING btree (document_metadata_id);


--
-- Name: idx_ai_knowledge_chunk_embedding_hnsw; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_ai_knowledge_chunk_embedding_hnsw ON public.ai_knowledge_chunk USING hnsw (embedding extensions.vector_cosine_ops) WHERE (embedding IS NOT NULL);


--
-- Name: idx_ai_knowledge_chunk_enabled_sort; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_ai_knowledge_chunk_enabled_sort ON public.ai_knowledge_chunk USING btree (enabled, sort_order, section);


--
-- Name: idx_ai_message_conversation_created; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_ai_message_conversation_created ON public.ai_message USING btree (conversation_id, created_at);


--
-- Name: idx_alert_escalation; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_alert_escalation ON public.tracking_alerts USING btree (next_escalation_at) WHERE ((status)::text = ANY (ARRAY[('OPEN'::character varying)::text, ('ACKNOWLEDGED'::character varying)::text]));


--
-- Name: idx_alert_plan_status; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_alert_plan_status ON public.tracking_alerts USING btree (operation_plan_id, status, last_occurred_at DESC);


--
-- Name: idx_attendance_records_session_checkpoint_status; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_attendance_records_session_checkpoint_status ON public.attendance_records USING btree (session_id, checkpoint_id, final_status);


--
-- Name: idx_attendance_records_session_status; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_attendance_records_session_status ON public.attendance_records USING btree (session_id, final_status);


--
-- Name: idx_attendance_sessions_plan_item_status_vehicle; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_attendance_sessions_plan_item_status_vehicle ON public.attendance_sessions USING btree (operation_plan_item_id, status, operation_vehicle_id);


--
-- Name: idx_attendance_sessions_tour; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_attendance_sessions_tour ON public.attendance_sessions USING btree (tour_id, status, started_at DESC);


--
-- Name: idx_audit_logs_actor; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_audit_logs_actor ON public.audit_logs USING btree (actor_account_id, created_at DESC);


--
-- Name: idx_audit_logs_domain_created; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_audit_logs_domain_created ON public.audit_logs USING btree (domain, created_at DESC);


--
-- Name: idx_audit_logs_target; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_audit_logs_target ON public.audit_logs USING btree (target_id, domain);


--
-- Name: idx_auth_records_active; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_auth_records_active ON public.authorization_records USING btree (operation_plan_id, roster_student_id, scope) WHERE (superseded_at IS NULL);


--
-- Name: idx_auth_records_plan_student; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_auth_records_plan_student ON public.authorization_records USING btree (operation_plan_id, roster_student_id, scope, confirmed_at DESC);


--
-- Name: idx_blog_posts_author; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_blog_posts_author ON public.blog_posts USING btree (author_id);


--
-- Name: idx_blog_posts_category; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_blog_posts_category ON public.blog_posts USING btree (category, status, published_at DESC);


--
-- Name: idx_blog_posts_public; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_blog_posts_public ON public.blog_posts USING btree (status, published_at DESC);


--
-- Name: idx_booking_roster_operation_plan_class; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_booking_roster_operation_plan_class ON public.booking_roster_students USING btree (operation_plan_id, normalized_class_name);


--
-- Name: idx_booking_roster_operation_plan_parent_phone_hash; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_booking_roster_operation_plan_parent_phone_hash ON public.booking_roster_students USING btree (operation_plan_id, parent_phone_hash) WHERE ((roster_status)::text = 'ACTIVE'::text);


--
-- Name: idx_booking_roster_retention; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_booking_roster_retention ON public.booking_roster_students USING btree (retention_expires_at) WHERE (anonymized_at IS NULL);


--
-- Name: idx_booking_roster_school; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_booking_roster_school ON public.booking_roster_students USING btree (school_id);


--
-- Name: idx_booking_roster_students_fallback_key_hash; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_booking_roster_students_fallback_key_hash ON public.booking_roster_students USING btree (fallback_key_hash) WHERE ((fallback_key_hash IS NOT NULL) AND ((roster_status)::text = 'ACTIVE'::text) AND (anonymized_at IS NULL));


--
-- Name: idx_booking_roster_students_identity_number_hash; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_booking_roster_students_identity_number_hash ON public.booking_roster_students USING btree (identity_number_hash) WHERE ((identity_number_hash IS NOT NULL) AND ((roster_status)::text = 'ACTIVE'::text) AND (anonymized_at IS NULL));


--
-- Name: idx_booking_roster_students_parent_phone_hash; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_booking_roster_students_parent_phone_hash ON public.booking_roster_students USING btree (parent_phone_hash) WHERE ((parent_phone_hash IS NOT NULL) AND ((roster_status)::text = 'ACTIVE'::text));


--
-- Name: idx_booking_roster_students_parent_phone_hash_active; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_booking_roster_students_parent_phone_hash_active ON public.booking_roster_students USING btree (parent_phone_hash) WHERE ((parent_phone_hash IS NOT NULL) AND ((roster_status)::text = 'ACTIVE'::text) AND (anonymized_at IS NULL));


--
-- Name: idx_booking_roster_students_profile_image; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_booking_roster_students_profile_image ON public.booking_roster_students USING btree (profile_image_uploaded_at DESC) WHERE (profile_image_url IS NOT NULL);


--
-- Name: idx_booking_transfer_histories_booking_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_booking_transfer_histories_booking_id ON public.booking_transfer_histories USING btree (booking_id);


--
-- Name: idx_bookings_sales_staff_profile_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_bookings_sales_staff_profile_id ON public.bookings USING btree (sales_staff_profile_id) WHERE (sales_staff_profile_id IS NOT NULL);


--
-- Name: idx_bookings_school_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_bookings_school_id ON public.bookings USING btree (school_id);


--
-- Name: idx_bookings_status; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_bookings_status ON public.bookings USING btree (status);


--
-- Name: idx_brs_parent_email_hash; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_brs_parent_email_hash ON public.booking_roster_students USING btree (parent_email_hash) WHERE ((parent_email_hash IS NOT NULL) AND ((roster_status)::text = 'ACTIVE'::text));


--
-- Name: idx_checkpoint_event_journey_occurred; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_checkpoint_event_journey_occurred ON public.operation_checkpoint_events USING btree (journey_id, occurred_at DESC);


--
-- Name: idx_contracts_one_active_per_version; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX idx_contracts_one_active_per_version ON public.contracts USING btree (booking_version_id) WHERE ((status)::text = ANY (ARRAY[('DRAFT'::character varying)::text, ('PENDING_REVIEW'::character varying)::text, ('APPROVED_FOR_SIGNING'::character varying)::text, ('SIGNED'::character varying)::text]));


--
-- Name: idx_data_anonymization_requests_target; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_data_anonymization_requests_target ON public.data_anonymization_requests USING btree (target_account_id, status);


--
-- Name: idx_device_tokens_account; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_device_tokens_account ON public.device_tokens USING btree (account_id);


--
-- Name: idx_face_embedding_active_roster; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_face_embedding_active_roster ON public.face_embedding USING btree (roster_student_id) WHERE ((status)::text = 'ACTIVE'::text);


--
-- Name: idx_face_embedding_status; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_face_embedding_status ON public.face_embedding USING btree (status);


--
-- Name: idx_face_embedding_vector; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_face_embedding_vector ON public.face_embedding USING ivfflat (embedding extensions.vector_cosine_ops) WITH (lists='100');


--
-- Name: idx_incident_reports_open_created; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_incident_reports_open_created ON public.incident_reports USING btree (status, created_at) WHERE ((status)::text = 'OPEN'::text);


--
-- Name: idx_incident_reports_reporter; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_incident_reports_reporter ON public.incident_reports USING btree (reporter_id, created_at DESC);


--
-- Name: idx_incident_reports_status; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_incident_reports_status ON public.incident_reports USING btree (status, created_at DESC);


--
-- Name: idx_incident_reports_tour_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_incident_reports_tour_id ON public.incident_reports USING btree (tour_id, created_at DESC);


--
-- Name: idx_media_face_matches_media_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_media_face_matches_media_id ON public.media_face_matches USING btree (media_id);


--
-- Name: idx_media_face_matches_status_confidence; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_media_face_matches_status_confidence ON public.media_face_matches USING btree (match_status, confidence);


--
-- Name: idx_media_face_matches_student_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_media_face_matches_student_id ON public.media_face_matches USING btree (student_id);


--
-- Name: idx_notification_recipients_account_unread; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_notification_recipients_account_unread ON public.notification_recipients USING btree (account_id, read_at) WHERE (read_at IS NULL);


--
-- Name: idx_notifications_created_at; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_notifications_created_at ON public.notifications USING btree (created_at DESC);


--
-- Name: idx_oce_journey_checkpoint_type; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_oce_journey_checkpoint_type ON public.operation_checkpoint_events USING btree (journey_id, checkpoint_id, event_type);


--
-- Name: idx_operation_checkpoints_destination; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_operation_checkpoints_destination ON public.operation_checkpoints USING btree (operation_plan_id, destination_id);


--
-- Name: idx_operation_checkpoints_plan_sort; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_operation_checkpoints_plan_sort ON public.operation_checkpoints USING btree (operation_plan_id, sort_order);


--
-- Name: idx_operation_plan_items_anchor; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_operation_plan_items_anchor ON public.operation_plan_items USING btree (anchor_checkpoint_id);


--
-- Name: idx_operation_plan_items_plan; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_operation_plan_items_plan ON public.operation_plan_items USING btree (operation_plan_id, sort_order);


--
-- Name: idx_operation_plan_items_vehicle; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_operation_plan_items_vehicle ON public.operation_plan_items USING btree (operation_vehicle_id);


--
-- Name: idx_operation_vehicles_plan; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_operation_vehicles_plan ON public.operation_vehicles USING btree (operation_plan_id);


--
-- Name: idx_parent_invitations_account; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_parent_invitations_account ON public.parent_invitations USING btree (account_id, status);


--
-- Name: idx_parent_invitations_plan; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_parent_invitations_plan ON public.parent_invitations USING btree (operation_plan_id, status);


--
-- Name: idx_parent_links_parent_profile; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_parent_links_parent_profile ON public.parent_links USING btree (parent_profile_id);


--
-- Name: idx_parent_links_roster_accompanying; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_parent_links_roster_accompanying ON public.parent_links USING btree (roster_accompanying_id);


--
-- Name: idx_parent_links_student; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_parent_links_student ON public.parent_links USING btree (student_id) WHERE (student_id IS NOT NULL);


--
-- Name: idx_parent_links_trip; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_parent_links_trip ON public.parent_links USING btree (operation_plan_id, roster_student_id) WHERE ((link_type)::text = 'TRIP'::text);


--
-- Name: idx_parent_links_type; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_parent_links_type ON public.parent_links USING btree (link_type);


--
-- Name: idx_roster_batches_booking_school; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_roster_batches_booking_school ON public.roster_import_batches USING btree (booking_id, school_id);


--
-- Name: idx_roster_batches_retention; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_roster_batches_retention ON public.roster_import_batches USING btree (retention_expires_at) WHERE (anonymized_at IS NULL);


--
-- Name: idx_roster_student_medical_severity; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_roster_student_medical_severity ON public.roster_student_medical USING btree (severity) WHERE ((severity)::text <> 'NONE'::text);


--
-- Name: idx_telemetry_plan_guide_recorded; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_telemetry_plan_guide_recorded ON public.telemetry_events USING btree (operation_plan_id, tour_guide_id, recorded_at DESC);


--
-- Name: idx_telemetry_plan_vehicle_recorded; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_telemetry_plan_vehicle_recorded ON public.telemetry_events USING btree (operation_plan_id, operation_vehicle_id, recorded_at DESC);


--
-- Name: idx_telemetry_recorded_brin; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_telemetry_recorded_brin ON public.telemetry_events USING brin (recorded_at);


--
-- Name: idx_tour_cancellations_booking; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_tour_cancellations_booking ON public.tour_cancellations USING btree (booking_id);


--
-- Name: idx_tour_cancellations_status; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_tour_cancellations_status ON public.tour_cancellations USING btree (status);


--
-- Name: idx_tour_closing_checklists_status; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_tour_closing_checklists_status ON public.tour_closing_checklists USING btree (status);


--
-- Name: idx_tour_media_group_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_tour_media_group_id ON public.tour_media USING btree (group_id);


--
-- Name: idx_tour_media_incident_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_tour_media_incident_id ON public.tour_media USING btree (incident_id) WHERE (incident_id IS NOT NULL);


--
-- Name: idx_tour_media_interactions_gin; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_tour_media_interactions_gin ON public.tour_media USING gin (interactions);


--
-- Name: idx_tour_media_operation_vehicle; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_tour_media_operation_vehicle ON public.tour_media USING btree (operation_vehicle_id);


--
-- Name: idx_tour_media_tour_activity; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_tour_media_tour_activity ON public.tour_media USING btree (tour_id, activity_id) WHERE (activity_id IS NOT NULL);


--
-- Name: idx_tour_media_tour_checkpoint; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_tour_media_tour_checkpoint ON public.tour_media USING btree (tour_id, checkpoint_id) WHERE (checkpoint_id IS NOT NULL);


--
-- Name: idx_tour_media_tour_face_status; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_tour_media_tour_face_status ON public.tour_media USING btree (tour_id, face_processing_status, created_at DESC);


--
-- Name: idx_tour_media_tour_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_tour_media_tour_id ON public.tour_media USING btree (tour_id);


--
-- Name: idx_tour_package_images_package_sort; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_tour_package_images_package_sort ON public.tour_package_images USING btree (tour_package_id, sort_order);


--
-- Name: idx_tour_package_itinerary_item_package_sort; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_tour_package_itinerary_item_package_sort ON public.tour_package_itinerary_item USING btree (tour_package_id, sort_order, day_no, time_of_day);


--
-- Name: idx_tour_settlements_booking; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_tour_settlements_booking ON public.tour_settlements USING btree (booking_id);


--
-- Name: idx_trip_field_grants_account_plan; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_trip_field_grants_account_plan ON public.trip_field_grants USING btree (account_id, operation_plan_id, status);


--
-- Name: idx_trip_field_grants_expires; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_trip_field_grants_expires ON public.trip_field_grants USING btree (expires_at) WHERE ((status)::text = 'ACTIVE'::text);


--
-- Name: idx_user_profiles_account; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_user_profiles_account ON public.user_profiles USING btree (account_id);


--
-- Name: idx_user_profiles_role; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_user_profiles_role ON public.user_profiles USING btree (role_type);


--
-- Name: idx_user_profiles_school; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_user_profiles_school ON public.user_profiles USING btree (school_id) WHERE (school_id IS NOT NULL);


--
-- Name: idx_vehicle_roster_vehicle_active; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_vehicle_roster_vehicle_active ON public.operation_vehicle_rosters USING btree (operation_vehicle_id, active);


--
-- Name: uk_booking_roster_operation_plan_identity; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uk_booking_roster_operation_plan_identity ON public.booking_roster_students USING btree (operation_plan_id, roster_identity_hash) WHERE ((roster_status)::text = 'ACTIVE'::text);


--
-- Name: uk_booking_roster_operation_plan_student_code; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uk_booking_roster_operation_plan_student_code ON public.booking_roster_students USING btree (operation_plan_id, student_code_hash) WHERE ((student_code_hash IS NOT NULL) AND ((roster_status)::text = 'ACTIVE'::text));


--
-- Name: uk_parent_links_active_trip; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uk_parent_links_active_trip ON public.parent_links USING btree (parent_profile_id, operation_plan_id, roster_student_id) WHERE (((link_type)::text = 'TRIP'::text) AND ((status)::text = 'ACTIVE'::text) AND (parent_profile_id IS NOT NULL) AND (operation_plan_id IS NOT NULL) AND (roster_student_id IS NOT NULL));


--
-- Name: uk_roster_import_file; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uk_roster_import_file ON public.roster_import_batches USING btree (booking_id, school_id, file_hash);


--
-- Name: uq_accompanying_identity_per_plan; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uq_accompanying_identity_per_plan ON public.booking_roster_accompanying USING btree (operation_plan_id, accompanying_identity_hash) WHERE ((roster_status)::text = 'ACTIVE'::text);


--
-- Name: uq_active_vehicle_journey; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uq_active_vehicle_journey ON public.vehicle_journeys USING btree (operation_vehicle_id) WHERE ((status)::text <> 'COMPLETED'::text);


--
-- Name: uq_active_vehicle_roster_student; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uq_active_vehicle_roster_student ON public.operation_vehicle_rosters USING btree (operation_plan_id, roster_student_id) WHERE active;


--
-- Name: uq_ai_conversation_session_id; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uq_ai_conversation_session_id ON public.ai_conversation USING btree (session_id);


--
-- Name: uq_attendance_open_per_vehicle_checkpoint; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uq_attendance_open_per_vehicle_checkpoint ON public.attendance_sessions USING btree (tour_id, operation_checkpoint_id, operation_vehicle_id) WHERE (((status)::text = 'OPEN'::text) AND (operation_vehicle_id IS NOT NULL));


--
-- Name: uq_booking_roster_operation_plan_student_compat; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uq_booking_roster_operation_plan_student_compat ON public.booking_roster_students USING btree (operation_plan_id, student_id) WHERE (student_id IS NOT NULL);


--
-- Name: uq_booking_roster_student_compat; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uq_booking_roster_student_compat ON public.booking_roster_students USING btree (operation_plan_id, student_id) WHERE (student_id IS NOT NULL);


--
-- Name: uq_checkpoint_event_idempotency; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uq_checkpoint_event_idempotency ON public.operation_checkpoint_events USING btree (idempotency_key) WHERE (idempotency_key IS NOT NULL);


--
-- Name: uq_incident_idempotency; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uq_incident_idempotency ON public.incident_reports USING btree (idempotency_key) WHERE (idempotency_key IS NOT NULL);


--
-- Name: uq_oce_idempotency_key; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uq_oce_idempotency_key ON public.operation_checkpoint_events USING btree (idempotency_key) WHERE (idempotency_key IS NOT NULL);


--
-- Name: uq_open_tracking_alert; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uq_open_tracking_alert ON public.tracking_alerts USING btree (dedupe_key) WHERE ((status)::text = ANY (ARRAY[('OPEN'::character varying)::text, ('ACKNOWLEDGED'::character varying)::text]));


--
-- Name: uq_operation_vehicles_plan_external_label; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uq_operation_vehicles_plan_external_label ON public.operation_vehicles USING btree (operation_plan_id, lower((external_label)::text)) WHERE (external_label IS NOT NULL);


--
-- Name: uq_parent_invitations_pending_account_plan_kind; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uq_parent_invitations_pending_account_plan_kind ON public.parent_invitations USING btree (account_id, operation_plan_id, invite_kind) WHERE ((status)::text = 'PENDING'::text);


--
-- Name: uq_parent_invitations_token_hash; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uq_parent_invitations_token_hash ON public.parent_invitations USING btree (token_hash);


--
-- Name: uq_schools_school_code; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uq_schools_school_code ON public.schools USING btree (school_code) WHERE (school_code IS NOT NULL);


--
-- Name: uq_tour_cancellations_booking_executed; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uq_tour_cancellations_booking_executed ON public.tour_cancellations USING btree (booking_id) WHERE ((status)::text = 'EXECUTED'::text);


--
-- Name: uq_tour_cancellations_booking_open_request; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uq_tour_cancellations_booking_open_request ON public.tour_cancellations USING btree (booking_id) WHERE ((status)::text = 'REQUESTED'::text);


--
-- Name: uq_trip_field_grants_active_accompanying; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uq_trip_field_grants_active_accompanying ON public.trip_field_grants USING btree (accompanying_id) WHERE ((status)::text = 'ACTIVE'::text);


--
-- Name: uq_user_profiles_guide_code; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uq_user_profiles_guide_code ON public.user_profiles USING btree (guide_code) WHERE (guide_code IS NOT NULL);


--
-- Name: ux_contract_templates_name_version; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX ux_contract_templates_name_version ON public.contract_templates USING btree (name, version);


--
-- Name: ux_face_embedding_primary_active_per_source; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX ux_face_embedding_primary_active_per_source ON public.face_embedding USING btree (roster_student_id, embedding_source) WHERE ((is_primary = true) AND ((status)::text = 'ACTIVE'::text));


--
-- Name: ux_tour_package_images_one_cover; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX ux_tour_package_images_one_cover ON public.tour_package_images USING btree (tour_package_id) WHERE (is_cover = true);


--
-- Name: attendance_records attendance_records_overridden_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.attendance_records
    ADD CONSTRAINT attendance_records_overridden_by_fkey FOREIGN KEY (overridden_by) REFERENCES public.accounts(id);


--
-- Name: attendance_records attendance_records_session_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.attendance_records
    ADD CONSTRAINT attendance_records_session_id_fkey FOREIGN KEY (session_id) REFERENCES public.attendance_sessions(id) ON DELETE CASCADE;


--
-- Name: attendance_sessions attendance_sessions_closed_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.attendance_sessions
    ADD CONSTRAINT attendance_sessions_closed_by_fkey FOREIGN KEY (closed_by) REFERENCES public.accounts(id);


--
-- Name: attendance_sessions attendance_sessions_operation_vehicle_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.attendance_sessions
    ADD CONSTRAINT attendance_sessions_operation_vehicle_id_fkey FOREIGN KEY (operation_vehicle_id) REFERENCES public.operation_vehicles(id);


--
-- Name: attendance_sessions attendance_sessions_started_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.attendance_sessions
    ADD CONSTRAINT attendance_sessions_started_by_fkey FOREIGN KEY (started_by) REFERENCES public.accounts(id);


--
-- Name: authorization_records authorization_records_operation_plan_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.authorization_records
    ADD CONSTRAINT authorization_records_operation_plan_id_fkey FOREIGN KEY (operation_plan_id) REFERENCES public.operation_plans(id) ON DELETE CASCADE;


--
-- Name: authorization_records authorization_records_roster_student_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.authorization_records
    ADD CONSTRAINT authorization_records_roster_student_id_fkey FOREIGN KEY (roster_student_id) REFERENCES public.booking_roster_students(id) ON DELETE CASCADE;


--
-- Name: booking_roster_students booking_roster_students_profile_image_document_metadata_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.booking_roster_students
    ADD CONSTRAINT booking_roster_students_profile_image_document_metadata_id_fkey FOREIGN KEY (profile_image_document_metadata_id) REFERENCES public.document_metadata(id);


--
-- Name: data_anonymization_requests data_anonymization_requests_requester_account_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.data_anonymization_requests
    ADD CONSTRAINT data_anonymization_requests_requester_account_id_fkey FOREIGN KEY (requester_account_id) REFERENCES public.accounts(id);


--
-- Name: data_anonymization_requests data_anonymization_requests_target_account_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.data_anonymization_requests
    ADD CONSTRAINT data_anonymization_requests_target_account_id_fkey FOREIGN KEY (target_account_id) REFERENCES public.accounts(id);


--
-- Name: device_tokens device_tokens_account_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.device_tokens
    ADD CONSTRAINT device_tokens_account_id_fkey FOREIGN KEY (account_id) REFERENCES public.accounts(id) ON DELETE CASCADE;


--
-- Name: contracts fk2n4r7961qt2d5x0vss2tkjb3d; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.contracts
    ADD CONSTRAINT fk2n4r7961qt2d5x0vss2tkjb3d FOREIGN KEY (booking_version_id) REFERENCES public.booking_versions(id);


--
-- Name: booking_versions fk32r93s47gaos67qpqfa8mpnbj; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.booking_versions
    ADD CONSTRAINT fk32r93s47gaos67qpqfa8mpnbj FOREIGN KEY (booking_id) REFERENCES public.bookings(id);


--
-- Name: tour_package_itinerary_item fk9syl94jmcmnmc8nyyvtuixig7; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tour_package_itinerary_item
    ADD CONSTRAINT fk9syl94jmcmnmc8nyyvtuixig7 FOREIGN KEY (activity_id) REFERENCES public.activity_templates(id);


--
-- Name: booking_roster_accompanying fk_accompanying_account; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.booking_roster_accompanying
    ADD CONSTRAINT fk_accompanying_account FOREIGN KEY (account_id) REFERENCES public.accounts(id) ON DELETE SET NULL;


--
-- Name: booking_roster_accompanying fk_accompanying_import_batch; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.booking_roster_accompanying
    ADD CONSTRAINT fk_accompanying_import_batch FOREIGN KEY (import_batch_id) REFERENCES public.roster_import_batches(id);


--
-- Name: booking_roster_accompanying fk_accompanying_plan; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.booking_roster_accompanying
    ADD CONSTRAINT fk_accompanying_plan FOREIGN KEY (operation_plan_id) REFERENCES public.operation_plans(id) ON DELETE CASCADE;


--
-- Name: booking_roster_accompanying fk_accompanying_school; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.booking_roster_accompanying
    ADD CONSTRAINT fk_accompanying_school FOREIGN KEY (school_id) REFERENCES public.schools(id) ON DELETE CASCADE;


--
-- Name: booking_roster_accompanying fk_accompanying_user_profile; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.booking_roster_accompanying
    ADD CONSTRAINT fk_accompanying_user_profile FOREIGN KEY (user_profile_id) REFERENCES public.user_profiles(id) ON DELETE SET NULL;


--
-- Name: booking_roster_accompanying fk_accompanying_vehicle; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.booking_roster_accompanying
    ADD CONSTRAINT fk_accompanying_vehicle FOREIGN KEY (operation_vehicle_id) REFERENCES public.operation_vehicles(id) ON DELETE SET NULL;


--
-- Name: account_roles fk_account_roles_account; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.account_roles
    ADD CONSTRAINT fk_account_roles_account FOREIGN KEY (account_id) REFERENCES public.accounts(id) ON DELETE CASCADE;


--
-- Name: account_roles fk_account_roles_role; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.account_roles
    ADD CONSTRAINT fk_account_roles_role FOREIGN KEY (role_id) REFERENCES public.roles(id) ON DELETE CASCADE;


--
-- Name: ai_conversation fk_ai_conversation_account; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_conversation
    ADD CONSTRAINT fk_ai_conversation_account FOREIGN KEY (account_id) REFERENCES public.accounts(id) ON DELETE SET NULL NOT VALID;


--
-- Name: ai_knowledge_chunk fk_ai_knowledge_chunk_document_metadata; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_knowledge_chunk
    ADD CONSTRAINT fk_ai_knowledge_chunk_document_metadata FOREIGN KEY (document_metadata_id) REFERENCES public.document_metadata(id);


--
-- Name: ai_message fk_ai_message_conversation; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_message
    ADD CONSTRAINT fk_ai_message_conversation FOREIGN KEY (conversation_id) REFERENCES public.ai_conversation(id) ON DELETE CASCADE;


--
-- Name: attendance_records fk_attendance_records_checkpoint; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.attendance_records
    ADD CONSTRAINT fk_attendance_records_checkpoint FOREIGN KEY (checkpoint_id) REFERENCES public.operation_checkpoints(id) ON DELETE SET NULL;


--
-- Name: attendance_sessions fk_attendance_sessions_checkpoint; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.attendance_sessions
    ADD CONSTRAINT fk_attendance_sessions_checkpoint FOREIGN KEY (operation_checkpoint_id) REFERENCES public.operation_checkpoints(id) ON DELETE SET NULL;


--
-- Name: attendance_sessions fk_attendance_sessions_plan_item; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.attendance_sessions
    ADD CONSTRAINT fk_attendance_sessions_plan_item FOREIGN KEY (operation_plan_item_id) REFERENCES public.operation_plan_items(id) ON DELETE RESTRICT;


--
-- Name: audit_logs fk_audit_logs_actor; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.audit_logs
    ADD CONSTRAINT fk_audit_logs_actor FOREIGN KEY (actor_account_id) REFERENCES public.accounts(id) ON DELETE SET NULL;


--
-- Name: blog_posts fk_blog_posts_author; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.blog_posts
    ADD CONSTRAINT fk_blog_posts_author FOREIGN KEY (author_id) REFERENCES public.accounts(id);


--
-- Name: booking_roster_students fk_booking_roster_students_import_batch; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.booking_roster_students
    ADD CONSTRAINT fk_booking_roster_students_import_batch FOREIGN KEY (import_batch_id) REFERENCES public.roster_import_batches(id);


--
-- Name: booking_roster_students fk_booking_roster_students_operation_plan; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.booking_roster_students
    ADD CONSTRAINT fk_booking_roster_students_operation_plan FOREIGN KEY (operation_plan_id) REFERENCES public.operation_plans(id) ON DELETE CASCADE;


--
-- Name: booking_roster_students fk_booking_roster_students_school; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.booking_roster_students
    ADD CONSTRAINT fk_booking_roster_students_school FOREIGN KEY (school_id) REFERENCES public.schools(id);


--
-- Name: operation_checkpoint_events fk_checkpoint_event_actor; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.operation_checkpoint_events
    ADD CONSTRAINT fk_checkpoint_event_actor FOREIGN KEY (actor_account_id) REFERENCES public.accounts(id);


--
-- Name: operation_checkpoint_events fk_checkpoint_event_checkpoint; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.operation_checkpoint_events
    ADD CONSTRAINT fk_checkpoint_event_checkpoint FOREIGN KEY (checkpoint_id) REFERENCES public.operation_checkpoints(id) ON DELETE CASCADE;


--
-- Name: operation_checkpoint_events fk_checkpoint_event_journey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.operation_checkpoint_events
    ADD CONSTRAINT fk_checkpoint_event_journey FOREIGN KEY (journey_id) REFERENCES public.vehicle_journeys(id);


--
-- Name: operation_checkpoint_events fk_checkpoint_event_telemetry; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.operation_checkpoint_events
    ADD CONSTRAINT fk_checkpoint_event_telemetry FOREIGN KEY (telemetry_event_id) REFERENCES public.telemetry_events(id);


--
-- Name: face_embedding fk_face_embedding_roster_student; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.face_embedding
    ADD CONSTRAINT fk_face_embedding_roster_student FOREIGN KEY (roster_student_id) REFERENCES public.booking_roster_students(id) ON DELETE CASCADE NOT VALID;


--
-- Name: incident_reports fk_incident_report_operation_plan; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.incident_reports
    ADD CONSTRAINT fk_incident_report_operation_plan FOREIGN KEY (operation_plan_id) REFERENCES public.operation_plans(id);


--
-- Name: incident_reports fk_incident_reports_acknowledged_by; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.incident_reports
    ADD CONSTRAINT fk_incident_reports_acknowledged_by FOREIGN KEY (acknowledged_by) REFERENCES public.accounts(id) ON DELETE SET NULL;


--
-- Name: incident_reports fk_incident_reports_last_checkpoint; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.incident_reports
    ADD CONSTRAINT fk_incident_reports_last_checkpoint FOREIGN KEY (last_checkpoint_id) REFERENCES public.operation_checkpoints(id) ON DELETE SET NULL;


--
-- Name: incident_reports fk_incident_reports_reporter; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.incident_reports
    ADD CONSTRAINT fk_incident_reports_reporter FOREIGN KEY (reporter_id) REFERENCES public.accounts(id) ON DELETE SET NULL;


--
-- Name: incident_reports fk_incident_reports_resolved_by; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.incident_reports
    ADD CONSTRAINT fk_incident_reports_resolved_by FOREIGN KEY (resolved_by) REFERENCES public.accounts(id) ON DELETE SET NULL;


--
-- Name: incident_reports fk_incident_reports_tour; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.incident_reports
    ADD CONSTRAINT fk_incident_reports_tour FOREIGN KEY (tour_id) REFERENCES public.bookings(id) ON DELETE CASCADE NOT VALID;


--
-- Name: vehicle_journeys fk_journey_completed_by; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.vehicle_journeys
    ADD CONSTRAINT fk_journey_completed_by FOREIGN KEY (completed_by_account_id) REFERENCES public.accounts(id);


--
-- Name: vehicle_journeys fk_journey_plan; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.vehicle_journeys
    ADD CONSTRAINT fk_journey_plan FOREIGN KEY (operation_plan_id) REFERENCES public.operation_plans(id);


--
-- Name: vehicle_journeys fk_journey_started_by; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.vehicle_journeys
    ADD CONSTRAINT fk_journey_started_by FOREIGN KEY (started_by_account_id) REFERENCES public.accounts(id);


--
-- Name: operation_checkpoints fk_operation_checkpoints_activity; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.operation_checkpoints
    ADD CONSTRAINT fk_operation_checkpoints_activity FOREIGN KEY (activity_id) REFERENCES public.activity_templates(id) ON DELETE SET NULL;


--
-- Name: operation_plan_items fk_operation_plan_items_vehicle; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.operation_plan_items
    ADD CONSTRAINT fk_operation_plan_items_vehicle FOREIGN KEY (operation_vehicle_id) REFERENCES public.operation_vehicles(id);


--
-- Name: operation_vehicles fk_operation_vehicles_guide; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.operation_vehicles
    ADD CONSTRAINT fk_operation_vehicles_guide FOREIGN KEY (tour_guide_profile_id) REFERENCES public.user_profiles(id) ON DELETE SET NULL;


--
-- Name: parent_links fk_parent_links_roster_accompanying; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.parent_links
    ADD CONSTRAINT fk_parent_links_roster_accompanying FOREIGN KEY (roster_accompanying_id) REFERENCES public.booking_roster_accompanying(id) ON DELETE SET NULL;


--
-- Name: roster_import_batches fk_roster_import_batches_booking; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.roster_import_batches
    ADD CONSTRAINT fk_roster_import_batches_booking FOREIGN KEY (booking_id) REFERENCES public.bookings(id);


--
-- Name: roster_import_batches fk_roster_import_batches_school; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.roster_import_batches
    ADD CONSTRAINT fk_roster_import_batches_school FOREIGN KEY (school_id) REFERENCES public.schools(id);


--
-- Name: roster_import_batches fk_roster_import_batches_uploaded_by; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.roster_import_batches
    ADD CONSTRAINT fk_roster_import_batches_uploaded_by FOREIGN KEY (uploaded_by_account_id) REFERENCES public.accounts(id) ON DELETE SET NULL;


--
-- Name: school_representative_registration_requests fk_school_rep_reg_profile; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.school_representative_registration_requests
    ADD CONSTRAINT fk_school_rep_reg_profile FOREIGN KEY (profile_id) REFERENCES public.user_profiles(id);


--
-- Name: telemetry_events fk_telemetry_operation_vehicle; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.telemetry_events
    ADD CONSTRAINT fk_telemetry_operation_vehicle FOREIGN KEY (operation_vehicle_id) REFERENCES public.operation_vehicles(id) ON DELETE SET NULL;


--
-- Name: tour_media fk_tour_media_operation_plan; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tour_media
    ADD CONSTRAINT fk_tour_media_operation_plan FOREIGN KEY (tour_id) REFERENCES public.operation_plans(id);


--
-- Name: tour_package_images fk_tour_package_images_created_by; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tour_package_images
    ADD CONSTRAINT fk_tour_package_images_created_by FOREIGN KEY (created_by_account_id) REFERENCES public.accounts(id);


--
-- Name: tour_package_images fk_tour_package_images_document; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tour_package_images
    ADD CONSTRAINT fk_tour_package_images_document FOREIGN KEY (document_metadata_id) REFERENCES public.document_metadata(id);


--
-- Name: tour_package_images fk_tour_package_images_package; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tour_package_images
    ADD CONSTRAINT fk_tour_package_images_package FOREIGN KEY (tour_package_id) REFERENCES public.tour_packages(id) ON DELETE CASCADE;


--
-- Name: tracking_alerts fk_tracking_alert_ack_account; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tracking_alerts
    ADD CONSTRAINT fk_tracking_alert_ack_account FOREIGN KEY (acknowledged_by_account_id) REFERENCES public.accounts(id);


--
-- Name: tracking_alerts fk_tracking_alert_plan; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tracking_alerts
    ADD CONSTRAINT fk_tracking_alert_plan FOREIGN KEY (operation_plan_id) REFERENCES public.operation_plans(id);


--
-- Name: tracking_alerts fk_tracking_alert_resolve_account; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tracking_alerts
    ADD CONSTRAINT fk_tracking_alert_resolve_account FOREIGN KEY (resolved_by_account_id) REFERENCES public.accounts(id);


--
-- Name: vehicle_journeys fk_vehicle_journey_operation_vehicle; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.vehicle_journeys
    ADD CONSTRAINT fk_vehicle_journey_operation_vehicle FOREIGN KEY (operation_vehicle_id) REFERENCES public.operation_vehicles(id) ON DELETE CASCADE;


--
-- Name: operation_vehicle_rosters fk_vehicle_roster_assigned_by; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.operation_vehicle_rosters
    ADD CONSTRAINT fk_vehicle_roster_assigned_by FOREIGN KEY (assigned_by_account_id) REFERENCES public.accounts(id);


--
-- Name: operation_vehicle_rosters fk_vehicle_roster_plan; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.operation_vehicle_rosters
    ADD CONSTRAINT fk_vehicle_roster_plan FOREIGN KEY (operation_plan_id) REFERENCES public.operation_plans(id);


--
-- Name: operation_vehicle_rosters fk_vehicle_roster_student; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.operation_vehicle_rosters
    ADD CONSTRAINT fk_vehicle_roster_student FOREIGN KEY (roster_student_id) REFERENCES public.booking_roster_students(id);


--
-- Name: school_representative_registration_requests fkb66u6ilve0nno0kag58csvatt; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.school_representative_registration_requests
    ADD CONSTRAINT fkb66u6ilve0nno0kag58csvatt FOREIGN KEY (school_id) REFERENCES public.schools(id);


--
-- Name: tour_package_itinerary_item fkbqe365vvikkhfrawvljfb7mec; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tour_package_itinerary_item
    ADD CONSTRAINT fkbqe365vvikkhfrawvljfb7mec FOREIGN KEY (tour_package_id) REFERENCES public.tour_packages(id);


--
-- Name: school_representative_registration_requests fkdrn5t3ej92dsvdljkihp1rs5h; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.school_representative_registration_requests
    ADD CONSTRAINT fkdrn5t3ej92dsvdljkihp1rs5h FOREIGN KEY (account_id) REFERENCES public.accounts(id);


--
-- Name: contracts fkedql6jmdb0su517s3bapsn70d; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.contracts
    ADD CONSTRAINT fkedql6jmdb0su517s3bapsn70d FOREIGN KEY (contract_template_id) REFERENCES public.contract_templates(id);


--
-- Name: activity_templates fks7pao5nn914nrkh1enyh0pylp; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.activity_templates
    ADD CONSTRAINT fks7pao5nn914nrkh1enyh0pylp FOREIGN KEY (destination_id) REFERENCES public.destinations(id);


--
-- Name: media_face_matches media_face_matches_media_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.media_face_matches
    ADD CONSTRAINT media_face_matches_media_id_fkey FOREIGN KEY (media_id) REFERENCES public.tour_media(id) ON DELETE CASCADE;


--
-- Name: media_face_matches media_face_matches_student_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.media_face_matches
    ADD CONSTRAINT media_face_matches_student_id_fkey FOREIGN KEY (student_id) REFERENCES public.booking_roster_students(id) ON DELETE SET NULL;


--
-- Name: notification_recipients notification_recipients_account_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.notification_recipients
    ADD CONSTRAINT notification_recipients_account_id_fkey FOREIGN KEY (account_id) REFERENCES public.accounts(id) ON DELETE CASCADE;


--
-- Name: notification_recipients notification_recipients_notification_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.notification_recipients
    ADD CONSTRAINT notification_recipients_notification_id_fkey FOREIGN KEY (notification_id) REFERENCES public.notifications(id) ON DELETE CASCADE;


--
-- Name: operation_checkpoints operation_checkpoints_operation_plan_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.operation_checkpoints
    ADD CONSTRAINT operation_checkpoints_operation_plan_id_fkey FOREIGN KEY (operation_plan_id) REFERENCES public.operation_plans(id) ON DELETE CASCADE;


--
-- Name: operation_plan_items operation_plan_items_anchor_checkpoint_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.operation_plan_items
    ADD CONSTRAINT operation_plan_items_anchor_checkpoint_id_fkey FOREIGN KEY (anchor_checkpoint_id) REFERENCES public.operation_checkpoints(id) ON DELETE SET NULL;


--
-- Name: operation_plan_items operation_plan_items_operation_plan_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.operation_plan_items
    ADD CONSTRAINT operation_plan_items_operation_plan_id_fkey FOREIGN KEY (operation_plan_id) REFERENCES public.operation_plans(id) ON DELETE CASCADE;


--
-- Name: operation_vehicles operation_vehicles_operation_plan_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.operation_vehicles
    ADD CONSTRAINT operation_vehicles_operation_plan_id_fkey FOREIGN KEY (operation_plan_id) REFERENCES public.operation_plans(id) ON DELETE CASCADE;


--
-- Name: parent_invitations parent_invitations_account_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.parent_invitations
    ADD CONSTRAINT parent_invitations_account_id_fkey FOREIGN KEY (account_id) REFERENCES public.accounts(id);


--
-- Name: parent_invitations parent_invitations_invited_by_account_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.parent_invitations
    ADD CONSTRAINT parent_invitations_invited_by_account_id_fkey FOREIGN KEY (invited_by_account_id) REFERENCES public.accounts(id);


--
-- Name: parent_invitations parent_invitations_operation_plan_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.parent_invitations
    ADD CONSTRAINT parent_invitations_operation_plan_id_fkey FOREIGN KEY (operation_plan_id) REFERENCES public.operation_plans(id);


--
-- Name: parent_invitations parent_invitations_parent_profile_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.parent_invitations
    ADD CONSTRAINT parent_invitations_parent_profile_id_fkey FOREIGN KEY (parent_profile_id) REFERENCES public.user_profiles(id);


--
-- Name: parent_links parent_links_parent_profile_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.parent_links
    ADD CONSTRAINT parent_links_parent_profile_id_fkey FOREIGN KEY (parent_profile_id) REFERENCES public.user_profiles(id) ON DELETE CASCADE;


--
-- Name: roster_student_medical roster_student_medical_roster_student_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.roster_student_medical
    ADD CONSTRAINT roster_student_medical_roster_student_id_fkey FOREIGN KEY (roster_student_id) REFERENCES public.booking_roster_students(id) ON DELETE CASCADE;


--
-- Name: tour_cancellations tour_cancellations_booking_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tour_cancellations
    ADD CONSTRAINT tour_cancellations_booking_id_fkey FOREIGN KEY (booking_id) REFERENCES public.bookings(id);


--
-- Name: tour_cancellations tour_cancellations_contract_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tour_cancellations
    ADD CONSTRAINT tour_cancellations_contract_id_fkey FOREIGN KEY (contract_id) REFERENCES public.contracts(id);


--
-- Name: tour_cancellations tour_cancellations_operation_plan_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tour_cancellations
    ADD CONSTRAINT tour_cancellations_operation_plan_id_fkey FOREIGN KEY (operation_plan_id) REFERENCES public.operation_plans(id);


--
-- Name: tour_closing_checklists tour_closing_checklists_operation_plan_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tour_closing_checklists
    ADD CONSTRAINT tour_closing_checklists_operation_plan_id_fkey FOREIGN KEY (operation_plan_id) REFERENCES public.operation_plans(id) ON DELETE CASCADE;


--
-- Name: tour_settlements tour_settlements_operation_plan_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tour_settlements
    ADD CONSTRAINT tour_settlements_operation_plan_id_fkey FOREIGN KEY (operation_plan_id) REFERENCES public.operation_plans(id);


--
-- Name: trip_field_grants trip_field_grants_accompanying_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.trip_field_grants
    ADD CONSTRAINT trip_field_grants_accompanying_id_fkey FOREIGN KEY (accompanying_id) REFERENCES public.booking_roster_accompanying(id);


--
-- Name: trip_field_grants trip_field_grants_account_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.trip_field_grants
    ADD CONSTRAINT trip_field_grants_account_id_fkey FOREIGN KEY (account_id) REFERENCES public.accounts(id);


--
-- Name: trip_field_grants trip_field_grants_invitation_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.trip_field_grants
    ADD CONSTRAINT trip_field_grants_invitation_id_fkey FOREIGN KEY (invitation_id) REFERENCES public.parent_invitations(id);


--
-- Name: trip_field_grants trip_field_grants_operation_plan_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.trip_field_grants
    ADD CONSTRAINT trip_field_grants_operation_plan_id_fkey FOREIGN KEY (operation_plan_id) REFERENCES public.operation_plans(id);


--
-- Name: trip_field_grants trip_field_grants_operation_vehicle_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.trip_field_grants
    ADD CONSTRAINT trip_field_grants_operation_vehicle_id_fkey FOREIGN KEY (operation_vehicle_id) REFERENCES public.operation_vehicles(id);


--
-- Name: user_profiles user_profiles_account_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.user_profiles
    ADD CONSTRAINT user_profiles_account_id_fkey FOREIGN KEY (account_id) REFERENCES public.accounts(id);


--
-- PostgreSQL database dump complete
--

\unrestrict ZdbmfiJgk5maRFkk0jOIwtocwc1SkMa17ujzz0V1WWNaxqmaCUi6CsP0kzuDJDO

