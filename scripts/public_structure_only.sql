--
-- PostgreSQL database dump
--

\restrict lPaCFe47xL2Qrae8c1kTFk3I113dfabTkZYOmYzlGVVxv7A1D6MswGpVtAG158Y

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
    assigned_at timestamp(6) with time zone NOT NULL,
    account_id uuid NOT NULL,
    role_id uuid NOT NULL
);


--
-- Name: accounts; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.accounts (
    must_change_password boolean NOT NULL,
    created_at timestamp(6) with time zone NOT NULL,
    invitation_activated_at timestamp(6) with time zone,
    terms_accepted_at timestamp(6) with time zone,
    updated_at timestamp(6) with time zone NOT NULL,
    id uuid NOT NULL,
    phone_number character varying(20),
    auth_provider character varying(32) NOT NULL,
    terms_version character varying(40),
    status character varying(64) NOT NULL,
    email character varying(254),
    full_name character varying(255),
    password_hash character varying(255),
    CONSTRAINT accounts_auth_provider_check CHECK (((auth_provider)::text = ANY ((ARRAY['LOCAL'::character varying, 'GOOGLE'::character varying, 'FACEBOOK'::character varying])::text[]))),
    CONSTRAINT accounts_status_check CHECK (((status)::text = ANY ((ARRAY['ACTIVE'::character varying, 'LOCKED'::character varying, 'SUSPENDED'::character varying, 'DEACTIVATED'::character varying, 'ANONYMIZED'::character varying, 'PENDING_SCHOOL_REVIEW'::character varying, 'PHONE_VERIFICATION_PENDING'::character varying, 'ADMIN_APPROVAL_PENDING'::character varying, 'REVISION_REQUIRED'::character varying, 'FINAL_REJECTED'::character varying])::text[])))
);


--
-- Name: activity_templates; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.activity_templates (
    created_at timestamp(6) with time zone NOT NULL,
    updated_at timestamp(6) with time zone NOT NULL,
    destination_id uuid NOT NULL,
    id uuid NOT NULL,
    kind character varying(20) DEFAULT 'NORMAL'::character varying NOT NULL,
    status character varying(20) NOT NULL,
    name character varying(200) NOT NULL,
    detail text,
    description_i18n jsonb,
    name_i18n jsonb,
    CONSTRAINT activity_templates_kind_check CHECK (((kind)::text = ANY ((ARRAY['NORMAL'::character varying, 'PICKUP'::character varying, 'DROPOFF'::character varying])::text[]))),
    CONSTRAINT activity_templates_status_check CHECK (((status)::text = ANY ((ARRAY['ACTIVE'::character varying, 'INACTIVE'::character varying])::text[])))
);


--
-- Name: ai_conversation; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.ai_conversation (
    created_at timestamp(6) with time zone NOT NULL,
    updated_at timestamp(6) with time zone NOT NULL,
    account_id uuid,
    id uuid NOT NULL,
    status character varying(16) NOT NULL,
    session_id character varying(64) NOT NULL
);


--
-- Name: ai_knowledge_chunk; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.ai_knowledge_chunk (
    enabled boolean NOT NULL,
    placeholder boolean NOT NULL,
    sort_order integer NOT NULL,
    created_at timestamp(6) with time zone NOT NULL,
    updated_at timestamp(6) with time zone NOT NULL,
    document_metadata_id uuid,
    id uuid NOT NULL,
    updated_by uuid,
    source_type character varying(32) NOT NULL,
    chunk_key character varying(64) NOT NULL,
    source_ref character varying(64),
    section character varying(120) NOT NULL,
    answer text NOT NULL,
    audience text NOT NULL,
    question text NOT NULL
);


--
-- Name: ai_message; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.ai_message (
    grounded boolean,
    created_at timestamp(6) with time zone NOT NULL,
    conversation_id uuid NOT NULL,
    id uuid NOT NULL,
    role character varying(16) NOT NULL,
    response_type character varying(32),
    content text NOT NULL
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
    created_at timestamp(6) with time zone NOT NULL,
    actor_account_id uuid,
    id uuid NOT NULL,
    target_id uuid,
    domain character varying(40) NOT NULL,
    from_status character varying(40),
    target_type character varying(40),
    to_status character varying(40),
    action character varying(80) NOT NULL,
    reason text,
    payload jsonb
);


--
-- Name: authorization_records; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.authorization_records (
    authorized boolean NOT NULL,
    confirmed_at timestamp(6) with time zone NOT NULL,
    created_at timestamp(6) with time zone NOT NULL,
    superseded_at timestamp(6) with time zone,
    confirmed_by uuid,
    evidence_document_id uuid,
    id uuid NOT NULL,
    operation_plan_id uuid NOT NULL,
    roster_student_id uuid NOT NULL,
    confirmation_channel character varying(32) NOT NULL,
    scope character varying(40) NOT NULL,
    confirmation_note character varying(255),
    reason character varying(255),
    consent_proof jsonb,
    CONSTRAINT authorization_records_scope_check CHECK (((scope)::text = ANY ((ARRAY['FACE_ATTENDANCE'::character varying, 'MEDIA_VISIBILITY'::character varying, 'GPS_TRACKING'::character varying])::text[])))
);


--
-- Name: blog_posts; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.blog_posts (
    created_at timestamp(6) with time zone NOT NULL,
    published_at timestamp(6) with time zone,
    updated_at timestamp(6) with time zone NOT NULL,
    author_id uuid NOT NULL,
    id uuid NOT NULL,
    status character varying(20) NOT NULL,
    category character varying(30) NOT NULL,
    author_name character varying(120) NOT NULL,
    slug character varying(180) NOT NULL,
    title character varying(200) NOT NULL,
    excerpt character varying(500) NOT NULL,
    cover_image_url character varying(1000),
    content text NOT NULL,
    content_i18n jsonb,
    excerpt_i18n jsonb,
    interactions jsonb NOT NULL,
    media jsonb NOT NULL,
    title_i18n jsonb,
    CONSTRAINT blog_posts_category_check CHECK (((category)::text = ANY ((ARRAY['NEWS'::character varying, 'ANNOUNCEMENT'::character varying, 'POLICY_UPDATE'::character varying, 'TOUR_STORY'::character varying])::text[]))),
    CONSTRAINT blog_posts_status_check CHECK (((status)::text = ANY ((ARRAY['DRAFT'::character varying, 'PUBLISHED'::character varying, 'ARCHIVED'::character varying])::text[])))
);


--
-- Name: booking_roster_accompanying; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.booking_roster_accompanying (
    row_number integer,
    anonymized_at timestamp(6) with time zone,
    created_at timestamp(6) with time zone NOT NULL,
    retention_expires_at timestamp(6) with time zone NOT NULL,
    updated_at timestamp(6) with time zone NOT NULL,
    account_id uuid,
    id uuid NOT NULL,
    import_batch_id uuid,
    operation_plan_id uuid NOT NULL,
    operation_vehicle_id uuid,
    school_id uuid NOT NULL,
    user_profile_id uuid,
    phone_masked character varying(20),
    account_provision_status character varying(30) NOT NULL,
    participant_role character varying(30) NOT NULL,
    roster_status character varying(32) NOT NULL,
    assigned_class_name character varying(80),
    accompanying_identity_hash character varying(128) NOT NULL,
    phone_hash character varying(128),
    full_name_masked character varying(160),
    email_encrypted character varying(512),
    full_name_encrypted character varying(512) NOT NULL,
    phone_encrypted character varying(255),
    CONSTRAINT booking_roster_accompanying_account_provision_status_check CHECK (((account_provision_status)::text = ANY ((ARRAY['PENDING'::character varying, 'PROVISIONED'::character varying, 'LINKED_EXISTING'::character varying, 'FAILED'::character varying, 'NOT_REQUIRED'::character varying])::text[]))),
    CONSTRAINT booking_roster_accompanying_participant_role_check CHECK (((participant_role)::text = ANY ((ARRAY['TEACHER'::character varying, 'HOMEROOM_TEACHER'::character varying, 'ACCOMPANYING_PARENT'::character varying, 'TOUR_GUIDE'::character varying, 'MEDICAL_STAFF'::character varying])::text[]))),
    CONSTRAINT booking_roster_accompanying_roster_status_check CHECK (((roster_status)::text = ANY ((ARRAY['ACTIVE'::character varying, 'WITHDRAWN'::character varying, 'ANONYMIZED'::character varying, 'DELETED'::character varying])::text[])))
);


--
-- Name: booking_roster_students; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.booking_roster_students (
    row_number integer NOT NULL,
    anonymized_at timestamp(6) with time zone,
    created_at timestamp(6) with time zone NOT NULL,
    retention_expires_at timestamp(6) with time zone NOT NULL,
    updated_at timestamp(6) with time zone NOT NULL,
    id uuid NOT NULL,
    import_batch_id uuid NOT NULL,
    operation_plan_id uuid NOT NULL,
    school_id uuid NOT NULL,
    gender character varying(20),
    parent_phone_masked character varying(32),
    roster_status character varying(32) NOT NULL,
    class_name character varying(80) NOT NULL,
    normalized_class_name character varying(80) NOT NULL,
    fallback_key_hash character varying(128),
    identity_number_hash character varying(128),
    parent_email_hash character varying(128),
    parent_phone_hash character varying(128),
    roster_identity_hash character varying(128) NOT NULL,
    student_code_hash character varying(128),
    full_name_masked character varying(160),
    full_name_encrypted character varying(512) NOT NULL,
    parent_email_encrypted character varying(512),
    parent_name_encrypted character varying(512),
    notes_encrypted character varying(1000),
    date_of_birth_encrypted character varying(255),
    parent_phone_encrypted character varying(255),
    face_samples jsonb,
    CONSTRAINT booking_roster_students_roster_status_check CHECK (((roster_status)::text = ANY ((ARRAY['ACTIVE'::character varying, 'ANONYMIZED'::character varying, 'DELETED'::character varying])::text[])))
);


--
-- Name: booking_transfer_histories; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.booking_transfer_histories (
    created_at timestamp(6) with time zone NOT NULL,
    booking_id uuid NOT NULL,
    from_sales_profile_id uuid,
    id uuid NOT NULL,
    to_sales_profile_id uuid,
    triggered_by_account_id uuid,
    assignment_type character varying(30) NOT NULL,
    reason character varying(1000),
    CONSTRAINT booking_transfer_histories_assignment_type_check CHECK (((assignment_type)::text = ANY ((ARRAY['AUTO_ASSIGN'::character varying, 'SALE_DECLINE'::character varying, 'MANAGER_REASSIGN'::character varying])::text[])))
);


--
-- Name: booking_versions; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.booking_versions (
    deposit_amount numeric(14,2) NOT NULL,
    deposit_percent numeric(5,2),
    number_of_parents integer NOT NULL,
    number_of_students integer NOT NULL,
    number_of_teachers integer NOT NULL,
    price_per_parent numeric(14,2) NOT NULL,
    price_per_student numeric(14,2) NOT NULL,
    price_per_teacher numeric(14,2) NOT NULL,
    version_no integer NOT NULL,
    created_at timestamp(6) with time zone NOT NULL,
    decided_at timestamp(6) with time zone,
    updated_at timestamp(6) with time zone NOT NULL,
    booking_id uuid NOT NULL,
    id uuid NOT NULL,
    representative_gender character varying(20),
    decision_source character varying(30),
    status character varying(40) NOT NULL,
    position_title character varying(100),
    representative_full_name character varying(200),
    decision_note character varying(1000),
    other_info character varying(2000),
    additional_items jsonb NOT NULL,
    itinerary jsonb NOT NULL,
    vehicles jsonb NOT NULL,
    CONSTRAINT booking_versions_decision_source_check CHECK (((decision_source)::text = ANY ((ARRAY['SCHOOL_ONLINE'::character varying, 'SALES_RECORDED'::character varying, 'CONTRACT_SIGNED'::character varying])::text[]))),
    CONSTRAINT booking_versions_status_check CHECK (((status)::text = ANY ((ARRAY['SENT'::character varying, 'ACCEPTED'::character varying, 'VOID'::character varying])::text[])))
);


--
-- Name: bookings; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.bookings (
    desired_tour_date date NOT NULL,
    expected_parent_count integer NOT NULL,
    expected_student_count integer NOT NULL,
    expected_teacher_count integer NOT NULL,
    confirmed_at timestamp(6) with time zone,
    created_at timestamp(6) with time zone NOT NULL,
    updated_at timestamp(6) with time zone NOT NULL,
    version bigint NOT NULL,
    confirmed_by_profile_id uuid,
    created_by_sales_profile_id uuid,
    id uuid NOT NULL,
    sales_staff_profile_id uuid,
    school_id uuid,
    school_representative_profile_id uuid NOT NULL,
    tour_package_id uuid,
    tour_request_id uuid,
    academic_year character varying(20),
    channel character varying(20) DEFAULT 'ONLINE'::character varying NOT NULL,
    status character varying(40) NOT NULL,
    target_grade character varying(40),
    special_requirements character varying(2000),
    declined_by_sales_ids jsonb,
    CONSTRAINT bookings_channel_check CHECK (((channel)::text = ANY ((ARRAY['ONLINE'::character varying, 'OFFLINE'::character varying])::text[]))),
    CONSTRAINT bookings_status_check CHECK (((status)::text = ANY ((ARRAY['DRAFT'::character varying, 'PENDING'::character varying, 'IN_CONSULTATION'::character varying, 'PROPOSAL_SENT'::character varying, 'ACCEPTED'::character varying, 'CONFIRMED'::character varying, 'ONGOING'::character varying, 'CANCELLED'::character varying, 'COMPLETED'::character varying])::text[])))
);


--
-- Name: contract_templates; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.contract_templates (
    version integer DEFAULT 1 NOT NULL,
    created_at timestamp(6) with time zone,
    updated_at timestamp(6) with time zone,
    id uuid NOT NULL,
    status character varying(20) DEFAULT 'ACTIVE'::character varying NOT NULL,
    name character varying(200) NOT NULL,
    content text,
    CONSTRAINT contract_templates_status_check CHECK (((status)::text = ANY ((ARRAY['DRAFT'::character varying, 'ACTIVE'::character varying, 'RETIRED'::character varying])::text[])))
);


--
-- Name: contracts; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.contracts (
    confirmed_deposit_amount numeric(14,2),
    confirmed_total_amount numeric(14,2),
    template_version integer,
    amounts_confirmed_at timestamp(6) with time zone,
    confirmed_currency character varying(8),
    created_at timestamp(6) with time zone NOT NULL,
    revenue_recognized_at timestamp(6) with time zone,
    reviewed_at timestamp(6) with time zone,
    submitted_at timestamp(6) with time zone,
    updated_at timestamp(6) with time zone NOT NULL,
    amounts_confirmed_by uuid,
    booking_version_id uuid NOT NULL,
    contract_template_id uuid,
    id uuid NOT NULL,
    reviewed_by_tour_manager_profile_id uuid,
    signed_document_id uuid,
    status character varying(40) NOT NULL,
    rejection_reason character varying(2000),
    content text,
    cancellation_policy_snapshot jsonb,
    variables jsonb,
    CONSTRAINT contracts_status_check CHECK (((status)::text = ANY ((ARRAY['DRAFT'::character varying, 'PENDING_REVIEW'::character varying, 'APPROVED_FOR_SIGNING'::character varying, 'SIGNED'::character varying, 'TERMINATED'::character varying, 'REJECTED'::character varying, 'SUBMITTED'::character varying, 'APPROVED'::character varying])::text[])))
);


--
-- Name: data_anonymization_requests; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.data_anonymization_requests (
    created_at timestamp(6) with time zone NOT NULL,
    resolved_at timestamp(6) with time zone,
    id uuid NOT NULL,
    requester_account_id uuid NOT NULL,
    resolved_by uuid,
    target_account_id uuid NOT NULL,
    status character varying(40) NOT NULL,
    reason character varying(500),
    CONSTRAINT data_anonymization_requests_status_check CHECK (((status)::text = ANY ((ARRAY['REQUESTED'::character varying, 'APPROVED'::character varying, 'COMPLETED'::character varying, 'REJECTED'::character varying])::text[])))
);


--
-- Name: destinations; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.destinations (
    last_updated_price numeric(14,2),
    latitude double precision,
    longitude double precision,
    created_at timestamp(6) with time zone NOT NULL,
    updated_at timestamp(6) with time zone NOT NULL,
    id uuid NOT NULL,
    phone character varying(20),
    status character varying(20) NOT NULL,
    contact_full_name character varying(200),
    destination_name character varying(200) NOT NULL,
    email character varying(254),
    address character varying(500),
    address_i18n jsonb,
    name_i18n jsonb,
    CONSTRAINT destinations_status_check CHECK (((status)::text = ANY ((ARRAY['ACTIVE'::character varying, 'INACTIVE'::character varying])::text[])))
);


--
-- Name: device_tokens; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.device_tokens (
    created_at timestamp(6) with time zone NOT NULL,
    updated_at timestamp(6) with time zone NOT NULL,
    account_id uuid NOT NULL,
    id uuid NOT NULL,
    platform character varying(20) NOT NULL,
    device_id character varying(120),
    token character varying(512) NOT NULL
);


--
-- Name: document_metadata; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.document_metadata (
    created_at timestamp(6) with time zone NOT NULL,
    size_bytes bigint NOT NULL,
    id uuid NOT NULL,
    visibility character varying(20) NOT NULL,
    storage_provider character varying(50) NOT NULL,
    checksum_sha256 character varying(64),
    mime_type character varying(100) NOT NULL,
    object_key character varying(1024) NOT NULL,
    bucket_name character varying(255) NOT NULL,
    etag character varying(255),
    original_filename character varying(255),
    version_id character varying(255)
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
    CONSTRAINT ck_face_embedding_source CHECK (((embedding_source)::text = ANY ((ARRAY['MOBILE_ONNX'::character varying, 'SERVER_INSIGHTFACE'::character varying])::text[])))
);


--
-- Name: incident_reports; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.incident_reports (
    is_offline_created boolean NOT NULL,
    latitude double precision,
    longitude double precision,
    acknowledged_at timestamp(6) with time zone,
    created_at timestamp(6) with time zone NOT NULL,
    incident_time timestamp(6) with time zone NOT NULL,
    resolved_at timestamp(6) with time zone,
    updated_at timestamp(6) with time zone NOT NULL,
    acknowledged_by uuid,
    id uuid NOT NULL,
    last_checkpoint_id uuid,
    operation_plan_id uuid,
    reporter_id uuid NOT NULL,
    resolved_by uuid,
    tour_id uuid NOT NULL,
    tour_instance_id uuid,
    severity character varying(20) NOT NULL,
    status character varying(20) NOT NULL,
    incident_type character varying(30) NOT NULL,
    reporter_role character varying(30) NOT NULL,
    idempotency_key character varying(120),
    title character varying(300) NOT NULL,
    location_text character varying(500),
    affected_student_ids text,
    description text,
    last_tracker_snapshot text,
    resolution_note text,
    evidences jsonb NOT NULL,
    operational_context_snapshot jsonb,
    tracking_snapshots jsonb NOT NULL,
    CONSTRAINT incident_reports_incident_type_check CHECK (((incident_type)::text = ANY ((ARRAY['MEDICAL'::character varying, 'BEHAVIORAL'::character varying, 'INJURY'::character varying, 'LOST_STUDENT'::character varying, 'DELAY'::character varying, 'PROPERTY_DAMAGE'::character varying, 'OTHER'::character varying])::text[]))),
    CONSTRAINT incident_reports_reporter_role_check CHECK (((reporter_role)::text = ANY ((ARRAY['TOUR_GUIDE'::character varying, 'TEACHER'::character varying, 'PARENT'::character varying, 'TOUR_OPERATOR_STAFF'::character varying, 'TOUR_MANAGER'::character varying, 'SYSTEM'::character varying])::text[]))),
    CONSTRAINT incident_reports_severity_check CHECK (((severity)::text = ANY ((ARRAY['LOW'::character varying, 'MEDIUM'::character varying, 'HIGH'::character varying, 'CRITICAL'::character varying])::text[]))),
    CONSTRAINT incident_reports_status_check CHECK (((status)::text = ANY ((ARRAY['OPEN'::character varying, 'ACKNOWLEDGED'::character varying, 'ESCALATED'::character varying, 'RESOLVED'::character varying, 'CLOSED'::character varying])::text[])))
);


--
-- Name: media_face_matches; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.media_face_matches (
    confidence numeric(38,2),
    created_at timestamp(6) with time zone NOT NULL,
    id uuid NOT NULL,
    media_id uuid NOT NULL,
    student_id uuid,
    match_status character varying(32) NOT NULL,
    provider character varying(64) NOT NULL,
    bounding_box text,
    provider_face_id character varying(255),
    student_display_name character varying(255),
    CONSTRAINT media_face_matches_match_status_check CHECK (((match_status)::text = ANY ((ARRAY['MATCHED'::character varying, 'UNKNOWN'::character varying, 'LOW_CONFIDENCE'::character varying])::text[])))
);


--
-- Name: notification_recipients; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.notification_recipients (
    created_at timestamp(6) with time zone NOT NULL,
    delivered_at timestamp(6) with time zone,
    read_at timestamp(6) with time zone,
    account_id uuid NOT NULL,
    id uuid NOT NULL,
    notification_id uuid NOT NULL,
    delivery_status character varying(20) NOT NULL,
    CONSTRAINT notification_recipients_delivery_status_check CHECK (((delivery_status)::text = ANY ((ARRAY['PENDING'::character varying, 'DELIVERED'::character varying, 'FAILED'::character varying, 'RETRYING'::character varying, 'ESCALATED'::character varying])::text[])))
);


--
-- Name: notifications; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.notifications (
    created_at timestamp(6) with time zone NOT NULL,
    id uuid NOT NULL,
    reference_id uuid,
    category character varying(20) NOT NULL,
    priority character varying(20) NOT NULL,
    reference_type character varying(40),
    type character varying(40) NOT NULL,
    source_event character varying(80),
    title character varying(200) NOT NULL,
    body text NOT NULL,
    payload jsonb,
    CONSTRAINT notifications_category_check CHECK (((category)::text = ANY ((ARRAY['ACTIVITY'::character varying, 'SAFETY'::character varying, 'SYSTEM'::character varying])::text[]))),
    CONSTRAINT notifications_priority_check CHECK (((priority)::text = ANY ((ARRAY['CRITICAL'::character varying, 'HIGH'::character varying, 'NORMAL'::character varying, 'LOW'::character varying])::text[]))),
    CONSTRAINT notifications_type_check CHECK (((type)::text = ANY ((ARRAY['BOOKING_UPDATE'::character varying, 'ATTENDANCE_ALERT'::character varying, 'INCIDENT_ALERT'::character varying, 'MISSING_STUDENT'::character varying, 'TRACKER_ALERT'::character varying, 'MEDIA_APPROVED'::character varying, 'MEDIA_REJECTED'::character varying, 'PAYMENT_UPDATE'::character varying, 'TOUR_READY'::character varying, 'TOUR_STATUS_UPDATE'::character varying, 'SYSTEM'::character varying])::text[])))
);


--
-- Name: operation_checkpoint_events; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.operation_checkpoint_events (
    created_at timestamp(6) with time zone,
    occurred_at timestamp(6) with time zone NOT NULL,
    actor_account_id uuid,
    checkpoint_id uuid NOT NULL,
    id uuid NOT NULL,
    journey_id uuid NOT NULL,
    telemetry_event_id uuid,
    source character varying(20) NOT NULL,
    event_type character varying(40) NOT NULL,
    idempotency_key character varying(120),
    manual_reason character varying(500)
);


--
-- Name: operation_checkpoints; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.operation_checkpoints (
    latitude double precision,
    longitude double precision,
    sort_order integer NOT NULL,
    created_at timestamp(6) with time zone NOT NULL,
    meal_allergy_confirmed_at timestamp(6) with time zone,
    planned_start timestamp(6) with time zone,
    updated_at timestamp(6) with time zone NOT NULL,
    activity_id uuid,
    destination_id uuid,
    id uuid NOT NULL,
    meal_allergy_confirmed_by uuid,
    operation_plan_id uuid NOT NULL,
    kind character varying(20) NOT NULL,
    name character varying(200) NOT NULL,
    description text
);


--
-- Name: operation_plan_items; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.operation_plan_items (
    required boolean NOT NULL,
    sort_order integer NOT NULL,
    created_at timestamp(6) with time zone NOT NULL,
    planned_end timestamp(6) with time zone,
    planned_start timestamp(6) with time zone,
    updated_at timestamp(6) with time zone NOT NULL,
    activity_id uuid,
    anchor_checkpoint_id uuid,
    id uuid NOT NULL,
    operation_plan_id uuid NOT NULL,
    operation_vehicle_id uuid,
    item_kind character varying(20) NOT NULL,
    title character varying(200) NOT NULL,
    actual_headcount_config jsonb NOT NULL,
    attendance_config jsonb NOT NULL,
    livestream_config jsonb NOT NULL,
    vehicle_inspection_config jsonb NOT NULL
);


--
-- Name: operation_plans; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.operation_plans (
    planned_date date,
    created_at timestamp(6) with time zone NOT NULL,
    pretrip_checklist_confirmed_at timestamp(6) with time zone,
    roster_locked_at timestamp(6) with time zone,
    school_roster_confirmed_at timestamp(6) with time zone,
    updated_at timestamp(6) with time zone NOT NULL,
    booking_id uuid NOT NULL,
    booking_version_id uuid,
    id uuid NOT NULL,
    lead_operator_staff_profile_id uuid,
    pretrip_checklist_confirmed_by uuid,
    school_roster_confirmed_by uuid,
    school_roster_confirmation_channel character varying(32),
    status character varying(40) NOT NULL,
    school_roster_confirmation_note character varying(255),
    insurance_documents jsonb,
    parent_consent_package jsonb,
    prep_tasks jsonb,
    staff jsonb,
    tracking_policy jsonb,
    CONSTRAINT operation_plans_status_check CHECK (((status)::text = ANY ((ARRAY['PENDING_PLANNING'::character varying, 'PLANNING'::character varying, 'IN_REVIEW'::character varying, 'APPROVED'::character varying, 'READY'::character varying, 'IN_PROGRESS'::character varying, 'COMPLETED'::character varying, 'CANCELLED'::character varying])::text[])))
);


--
-- Name: operation_vehicle_rosters; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.operation_vehicle_rosters (
    active boolean NOT NULL,
    assigned_at timestamp(6) with time zone NOT NULL,
    created_at timestamp(6) with time zone NOT NULL,
    unassigned_at timestamp(6) with time zone,
    updated_at timestamp(6) with time zone NOT NULL,
    assigned_by_account_id uuid,
    id uuid NOT NULL,
    operation_plan_id uuid NOT NULL,
    operation_vehicle_id uuid NOT NULL,
    roster_student_id uuid NOT NULL
);


--
-- Name: operation_vehicles; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.operation_vehicles (
    seat_capacity integer,
    created_at timestamp(6) with time zone NOT NULL,
    updated_at timestamp(6) with time zone NOT NULL,
    id uuid NOT NULL,
    operation_plan_id uuid NOT NULL,
    tour_guide_profile_id uuid,
    driver_phone character varying(20),
    plate_number character varying(20),
    external_label character varying(80),
    vehicle_type character varying(100) NOT NULL,
    driver_name character varying(150)
);


--
-- Name: parent_invitations; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.parent_invitations (
    send_count integer NOT NULL,
    created_at timestamp(6) with time zone NOT NULL,
    expires_at timestamp(6) with time zone NOT NULL,
    last_sent_at timestamp(6) with time zone NOT NULL,
    revoked_at timestamp(6) with time zone,
    updated_at timestamp(6) with time zone NOT NULL,
    used_at timestamp(6) with time zone,
    account_id uuid NOT NULL,
    id uuid NOT NULL,
    invited_by_account_id uuid NOT NULL,
    operation_plan_id uuid NOT NULL,
    parent_profile_id uuid NOT NULL,
    invite_kind character varying(20) NOT NULL,
    status character varying(32) NOT NULL,
    token_hash character varying(128) NOT NULL
);


--
-- Name: parent_links; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.parent_links (
    verified_by_system boolean,
    created_at timestamp(6) with time zone NOT NULL,
    expires_at timestamp(6) with time zone,
    linked_at timestamp(6) with time zone NOT NULL,
    revoked_at timestamp(6) with time zone,
    updated_at timestamp(6) with time zone NOT NULL,
    id uuid NOT NULL,
    operation_plan_id uuid NOT NULL,
    parent_profile_id uuid NOT NULL,
    parent_user_id uuid,
    roster_student_id uuid NOT NULL,
    school_id uuid,
    student_id uuid,
    link_status character varying(20),
    link_type character varying(20) NOT NULL,
    contact_phone character varying(32),
    status character varying(32) NOT NULL,
    relationship character varying(80),
    student_display_name character varying(150),
    guardian_name character varying(160),
    note character varying(500),
    revoked_reason text,
    attrs jsonb DEFAULT '{}'::jsonb NOT NULL,
    CONSTRAINT parent_links_status_check CHECK (((status)::text = ANY ((ARRAY['ACTIVE'::character varying, 'EXPIRED'::character varying, 'REVOKED'::character varying])::text[])))
);


--
-- Name: roles; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.roles (
    is_system_role boolean NOT NULL,
    created_at timestamp(6) with time zone NOT NULL,
    updated_at timestamp(6) with time zone NOT NULL,
    id uuid NOT NULL,
    code character varying(100) NOT NULL,
    name character varying(150) NOT NULL,
    description character varying(500),
    permissions jsonb NOT NULL
);


--
-- Name: roster_import_batches; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.roster_import_batches (
    failed_rows integer NOT NULL,
    success_rows integer NOT NULL,
    total_rows integer NOT NULL,
    anonymized_at timestamp(6) with time zone,
    completed_at timestamp(6) with time zone,
    retention_expires_at timestamp(6) with time zone NOT NULL,
    started_at timestamp(6) with time zone NOT NULL,
    booking_id uuid NOT NULL,
    id uuid NOT NULL,
    school_id uuid NOT NULL,
    uploaded_by_account_id uuid,
    status character varying(32) NOT NULL,
    failure_code character varying(80),
    file_hash character varying(128) NOT NULL,
    file_name character varying(255) NOT NULL,
    CONSTRAINT roster_import_batches_status_check CHECK (((status)::text = ANY ((ARRAY['STARTED'::character varying, 'SUCCESS'::character varying, 'PARTIAL_SUCCESS'::character varying, 'FAILED'::character varying, 'REJECTED'::character varying, 'ANONYMIZED'::character varying])::text[])))
);


--
-- Name: roster_student_medical; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.roster_student_medical (
    has_medical_condition boolean NOT NULL,
    updated_at timestamp(6) with time zone NOT NULL,
    roster_student_id uuid NOT NULL,
    severity character varying(16) NOT NULL,
    updated_by uuid,
    chronic_conditions_encrypted character varying(1000),
    dietary_restrictions_encrypted character varying(1000),
    emergency_note_encrypted character varying(1000),
    food_allergies_encrypted character varying(1000),
    medications_encrypted character varying(1000),
    other_allergies_encrypted character varying(1000),
    CONSTRAINT roster_student_medical_severity_check CHECK (((severity)::text = ANY ((ARRAY['NONE'::character varying, 'LOW'::character varying, 'MEDIUM'::character varying, 'CRITICAL'::character varying])::text[])))
);


--
-- Name: school_representative_registration_requests; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.school_representative_registration_requests (
    created_at timestamp(6) with time zone NOT NULL,
    updated_at timestamp(6) with time zone NOT NULL,
    version bigint NOT NULL,
    account_id uuid NOT NULL,
    id uuid NOT NULL,
    profile_id uuid NOT NULL,
    school_id uuid NOT NULL,
    status character varying(50) NOT NULL,
    CONSTRAINT school_representative_registration_requests_status_check CHECK (((status)::text = ANY ((ARRAY['PENDING_PHONE_VERIFICATION'::character varying, 'APPROVED'::character varying])::text[])))
);


--
-- Name: schools; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.schools (
    latitude double precision,
    longitude double precision,
    created_at timestamp(6) with time zone NOT NULL,
    updated_at timestamp(6) with time zone NOT NULL,
    id uuid NOT NULL,
    phone character varying(30) NOT NULL,
    status character varying(50) NOT NULL,
    address_line character varying(500) NOT NULL,
    website_url character varying(500),
    email character varying(255),
    name character varying(255) NOT NULL,
    CONSTRAINT schools_status_check CHECK (((status)::text = ANY ((ARRAY['PENDING_VERIFICATION'::character varying, 'ACTIVE'::character varying, 'SUSPENDED'::character varying, 'INACTIVE'::character varying, 'MERGED_DUPLICATE'::character varying])::text[])))
);


--
-- Name: system_policies; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.system_policies (
    created_at timestamp(6) with time zone NOT NULL,
    updated_at timestamp(6) with time zone NOT NULL,
    id uuid NOT NULL,
    updated_by uuid,
    category character varying(80) NOT NULL,
    code character varying(80) NOT NULL,
    name character varying(150) NOT NULL,
    description character varying(500),
    value_text character varying(500) NOT NULL,
    value_jsonb jsonb
);


--
-- Name: telemetry_events; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.telemetry_events (
    accuracy_meters numeric(38,2),
    altitude_meters numeric(10,2),
    battery_level integer,
    filtered_latitude numeric(9,6),
    filtered_longitude numeric(9,6),
    heading_degrees numeric(6,2),
    latitude numeric(9,6),
    longitude numeric(9,6),
    processed_at timestamp(6) with time zone,
    received_at timestamp(6) with time zone NOT NULL,
    recorded_at timestamp(6) with time zone NOT NULL,
    ingestion_source character varying(10) NOT NULL,
    event_id uuid,
    id uuid NOT NULL,
    operation_plan_id uuid,
    operation_vehicle_id uuid,
    tour_guide_id uuid NOT NULL,
    event_type character varying(20) NOT NULL,
    source_type character varying(20) NOT NULL,
    quality_status character varying(30) NOT NULL,
    quality_flags jsonb NOT NULL
);


--
-- Name: tour_cancellations; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.tour_cancellations (
    actual_refund numeric(14,2),
    amount_paid numeric(14,2),
    days_until_tour integer,
    deposit_amount numeric(14,2),
    fixed_fee numeric(14,2) NOT NULL,
    non_refundable_cost numeric(14,2) NOT NULL,
    suggested_refund numeric(14,2),
    created_at timestamp(6) with time zone NOT NULL,
    executed_at timestamp(6) with time zone,
    rejected_at timestamp(6) with time zone,
    updated_at timestamp(6) with time zone NOT NULL,
    booking_id uuid NOT NULL,
    contract_id uuid,
    executed_by_account_id uuid,
    id uuid NOT NULL,
    operation_plan_id uuid,
    policy_band character varying(16),
    rejected_by_account_id uuid,
    requested_by_account_id uuid,
    status character varying(24) NOT NULL,
    grounds character varying(32) NOT NULL,
    request_channel character varying(40),
    rejection_reason character varying(2000),
    reason character varying(3000),
    requested_by character varying(255),
    policy_snapshot jsonb NOT NULL,
    CONSTRAINT tour_cancellations_grounds_check CHECK (((grounds)::text = ANY ((ARRAY['SCHOOL'::character varying, 'OPERATOR_FAULT'::character varying, 'FORCE_MAJEURE'::character varying])::text[]))),
    CONSTRAINT tour_cancellations_policy_band_check CHECK (((policy_band)::text = ANY ((ARRAY['GTE14'::character varying, 'D7_13'::character varying, 'D3_6'::character varying, 'LT3'::character varying, 'FULL_REFUND'::character varying])::text[]))),
    CONSTRAINT tour_cancellations_status_check CHECK (((status)::text = ANY ((ARRAY['REQUESTED'::character varying, 'EXECUTED'::character varying, 'REJECTED'::character varying])::text[])))
);


--
-- Name: tour_closing_checklists; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.tour_closing_checklists (
    completed_at timestamp(6) with time zone,
    created_at timestamp(6) with time zone NOT NULL,
    updated_at timestamp(6) with time zone NOT NULL,
    completed_by uuid,
    id uuid NOT NULL,
    operation_plan_id uuid NOT NULL,
    status character varying(32) NOT NULL,
    feedbacks jsonb NOT NULL,
    gates jsonb NOT NULL,
    report_snapshot jsonb,
    CONSTRAINT tour_closing_checklists_status_check CHECK (((status)::text = ANY ((ARRAY['IN_PROGRESS'::character varying, 'READY_TO_COMPLETE'::character varying, 'COMPLETED'::character varying, 'REJECTED'::character varying])::text[])))
);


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
    captured_at timestamp(6) with time zone,
    created_at timestamp(6) with time zone NOT NULL,
    reviewed_at timestamp(6) with time zone,
    updated_at timestamp(6) with time zone NOT NULL,
    activity_id uuid,
    checkpoint_id uuid,
    document_metadata_id uuid NOT NULL,
    group_id uuid,
    id uuid NOT NULL,
    incident_id uuid,
    media_type character varying(16) NOT NULL,
    reviewed_by_account_id uuid,
    tour_id uuid NOT NULL,
    uploader_account_id uuid NOT NULL,
    face_processing_status character varying(32) NOT NULL,
    status character varying(32) NOT NULL,
    uploader_role character varying(64) NOT NULL,
    caption character varying(500),
    face_processing_error character varying(500),
    rejection_reason character varying(500),
    interactions jsonb NOT NULL,
    CONSTRAINT tour_media_face_processing_status_check CHECK (((face_processing_status)::text = ANY ((ARRAY['NOT_REQUIRED'::character varying, 'PROCESSING'::character varying, 'COMPLETED'::character varying, 'FAILED'::character varying])::text[]))),
    CONSTRAINT tour_media_media_type_check CHECK (((media_type)::text = ANY ((ARRAY['IMAGE'::character varying, 'VIDEO'::character varying])::text[]))),
    CONSTRAINT tour_media_status_check CHECK (((status)::text = ANY ((ARRAY['PENDING_REVIEW'::character varying, 'APPROVED'::character varying, 'REJECTED'::character varying, 'HIDDEN'::character varying, 'DELETED'::character varying])::text[])))
);


--
-- Name: tour_package_images; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.tour_package_images (
    is_cover boolean NOT NULL,
    sort_order integer NOT NULL,
    created_at timestamp(6) with time zone NOT NULL,
    updated_at timestamp(6) with time zone NOT NULL,
    created_by_account_id uuid NOT NULL,
    document_metadata_id uuid NOT NULL,
    id uuid NOT NULL,
    tour_package_id uuid NOT NULL,
    caption character varying(500)
);


--
-- Name: tour_package_itinerary_item; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.tour_package_itinerary_item (
    day_no integer NOT NULL,
    sort_order integer NOT NULL,
    time_of_day time(6) without time zone NOT NULL,
    created_at timestamp(6) with time zone NOT NULL,
    updated_at timestamp(6) with time zone NOT NULL,
    activity_id uuid,
    id uuid NOT NULL,
    tour_package_id uuid NOT NULL,
    kind character varying(20) NOT NULL,
    title character varying(200),
    description text,
    CONSTRAINT tour_package_itinerary_item_kind_check CHECK (((kind)::text = ANY ((ARRAY['NORMAL'::character varying, 'PICKUP'::character varying, 'DROPOFF'::character varying])::text[])))
);


--
-- Name: tour_packages; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.tour_packages (
    base_price numeric(14,2),
    duration_days integer,
    max_capacity integer,
    min_capacity integer,
    created_at timestamp(6) with time zone NOT NULL,
    updated_at timestamp(6) with time zone NOT NULL,
    created_by_staff_profile_id uuid NOT NULL,
    id uuid NOT NULL,
    updated_by_staff_profile_id uuid,
    status character varying(20) NOT NULL,
    target_grade character varying(100),
    name character varying(200) NOT NULL,
    description text,
    description_i18n jsonb,
    name_i18n jsonb,
    tags text[],
    target_grade_i18n jsonb,
    CONSTRAINT tour_packages_status_check CHECK (((status)::text = ANY ((ARRAY['DRAFT'::character varying, 'PUBLISHED'::character varying, 'ARCHIVED'::character varying, 'DEACTIVATED'::character varying])::text[])))
);


--
-- Name: tour_settlements; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.tour_settlements (
    confirmed_at timestamp(6) with time zone,
    created_at timestamp(6) with time zone NOT NULL,
    updated_at timestamp(6) with time zone NOT NULL,
    booking_id uuid NOT NULL,
    confirmed_by uuid,
    contract_id uuid,
    id uuid NOT NULL,
    operation_plan_id uuid NOT NULL,
    status character varying(24) NOT NULL,
    outcome character varying(32) NOT NULL,
    note character varying(3000),
    appendix_html text,
    actual jsonb NOT NULL,
    billed jsonb NOT NULL,
    contracted jsonb NOT NULL,
    CONSTRAINT tour_settlements_outcome_check CHECK (((outcome)::text = ANY ((ARRAY['PENDING'::character varying, 'NO_ADJUSTMENT'::character varying, 'APPENDIX_INCREASE'::character varying, 'APPENDIX_DECREASE'::character varying])::text[]))),
    CONSTRAINT tour_settlements_status_check CHECK (((status)::text = ANY ((ARRAY['DRAFT'::character varying, 'CONFIRMED'::character varying])::text[])))
);


--
-- Name: tracking_alerts; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.tracking_alerts (
    escalation_level integer NOT NULL,
    acknowledged_at timestamp(6) with time zone,
    created_at timestamp(6) with time zone,
    first_occurred_at timestamp(6) with time zone NOT NULL,
    last_occurred_at timestamp(6) with time zone NOT NULL,
    next_escalation_at timestamp(6) with time zone,
    resolved_at timestamp(6) with time zone,
    updated_at timestamp(6) with time zone,
    acknowledged_by_account_id uuid,
    id uuid NOT NULL,
    operation_plan_id uuid NOT NULL,
    resolved_by_account_id uuid,
    tour_guide_id uuid,
    severity character varying(20) NOT NULL,
    status character varying(20) NOT NULL,
    alert_type character varying(40) NOT NULL,
    title character varying(200) NOT NULL,
    dedupe_key character varying(240) NOT NULL,
    message character varying(1000) NOT NULL,
    resolution_note character varying(1000),
    evidence jsonb NOT NULL,
    CONSTRAINT ck_tracking_alert_type CHECK (((alert_type)::text = ANY ((ARRAY['LOW_BATTERY'::character varying, 'GPS_SIGNAL_LOST'::character varying, 'GPS_GAP_OVERRIDE'::character varying])::text[])))
);


--
-- Name: transactions; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.transactions (
    amount numeric(14,2) NOT NULL,
    created_at timestamp(6) with time zone NOT NULL,
    contract_id uuid NOT NULL,
    id uuid NOT NULL,
    type character varying(40) NOT NULL,
    CONSTRAINT transactions_type_check CHECK (((type)::text = ANY ((ARRAY['DEPOSIT'::character varying, 'BALANCE'::character varying, 'REFUND'::character varying])::text[])))
);


--
-- Name: trip_field_grants; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.trip_field_grants (
    created_at timestamp(6) with time zone NOT NULL,
    expires_at timestamp(6) with time zone NOT NULL,
    starts_at timestamp(6) with time zone NOT NULL,
    updated_at timestamp(6) with time zone NOT NULL,
    accompanying_id uuid NOT NULL,
    account_id uuid NOT NULL,
    id uuid NOT NULL,
    invitation_id uuid,
    operation_plan_id uuid NOT NULL,
    operation_vehicle_id uuid,
    status character varying(20) NOT NULL,
    vehicle_scope character varying(20) NOT NULL,
    participant_role character varying(40) NOT NULL,
    capabilities jsonb NOT NULL
);


--
-- Name: user_profiles; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.user_profiles (
    created_at timestamp(6) with time zone NOT NULL,
    last_assigned_at timestamp(6) with time zone,
    updated_at timestamp(6) with time zone NOT NULL,
    account_id uuid NOT NULL,
    created_by_account_id uuid,
    id uuid NOT NULL,
    school_id uuid NOT NULL,
    contact_phone character varying(20),
    guide_code character varying(20),
    status character varying(20),
    role_type character varying(40) NOT NULL,
    department character varying(150),
    full_name character varying(150) NOT NULL,
    position_title character varying(150) NOT NULL,
    contact_email character varying(254),
    license_url character varying(500),
    participation_reason character varying(1000),
    attrs jsonb,
    CONSTRAINT user_profiles_status_check CHECK (((status)::text = ANY ((ARRAY['ACTIVE'::character varying, 'INACTIVE'::character varying])::text[])))
);


--
-- Name: vehicle_journeys; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.vehicle_journeys (
    service_date date NOT NULL,
    arrived_at timestamp(6) with time zone,
    completed_at timestamp(6) with time zone,
    created_at timestamp(6) with time zone,
    departed_at timestamp(6) with time zone,
    updated_at timestamp(6) with time zone,
    version bigint NOT NULL,
    completed_by_account_id uuid,
    id uuid NOT NULL,
    operation_plan_id uuid NOT NULL,
    operation_vehicle_id uuid NOT NULL,
    started_by_account_id uuid,
    status character varying(30) NOT NULL
);


--
-- Name: account_roles account_roles_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.account_roles
    ADD CONSTRAINT account_roles_pkey PRIMARY KEY (account_id, role_id);


--
-- Name: accounts accounts_email_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.accounts
    ADD CONSTRAINT accounts_email_key UNIQUE (email);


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
-- Name: ai_conversation ai_conversation_session_id_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_conversation
    ADD CONSTRAINT ai_conversation_session_id_key UNIQUE (session_id);


--
-- Name: ai_knowledge_chunk ai_knowledge_chunk_chunk_key_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_knowledge_chunk
    ADD CONSTRAINT ai_knowledge_chunk_chunk_key_key UNIQUE (chunk_key);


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
-- Name: blog_posts blog_posts_slug_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.blog_posts
    ADD CONSTRAINT blog_posts_slug_key UNIQUE (slug);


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
-- Name: booking_transfer_histories booking_transfer_histories_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.booking_transfer_histories
    ADD CONSTRAINT booking_transfer_histories_pkey PRIMARY KEY (id);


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
    ADD CONSTRAINT ck_face_embedding_status CHECK (((status)::text = ANY ((ARRAY['ACTIVE'::character varying, 'REVOKED'::character varying, 'DELETED'::character varying])::text[]))) NOT VALID;


--
-- Name: contract_templates contract_templates_name_version_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.contract_templates
    ADD CONSTRAINT contract_templates_name_version_key UNIQUE (name, version);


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
-- Name: operation_plans operation_plans_booking_id_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.operation_plans
    ADD CONSTRAINT operation_plans_booking_id_key UNIQUE (booking_id);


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
-- Name: system_policies system_policies_code_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.system_policies
    ADD CONSTRAINT system_policies_code_key UNIQUE (code);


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
-- Name: transactions transactions_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.transactions
    ADD CONSTRAINT transactions_pkey PRIMARY KEY (id);


--
-- Name: trip_field_grants trip_field_grants_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.trip_field_grants
    ADD CONSTRAINT trip_field_grants_pkey PRIMARY KEY (id);


--
-- Name: attendance_records uq_attendance_records_session_checkpoint_student_id; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.attendance_records
    ADD CONSTRAINT uq_attendance_records_session_checkpoint_student_id UNIQUE (session_id, checkpoint_id, student_id);


--
-- Name: user_profiles user_profiles_account_id_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.user_profiles
    ADD CONSTRAINT user_profiles_account_id_key UNIQUE (account_id);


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
-- Name: idx_ai_knowledge_chunk_document_metadata; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_ai_knowledge_chunk_document_metadata ON public.ai_knowledge_chunk USING btree (document_metadata_id);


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
-- Name: idx_tour_media_tour_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_tour_media_tour_id ON public.tour_media USING btree (tour_id);


--
-- Name: uq_attendance_open_per_vehicle_checkpoint; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uq_attendance_open_per_vehicle_checkpoint ON public.attendance_sessions USING btree (tour_id, operation_checkpoint_id, operation_vehicle_id) WHERE (((status)::text = 'OPEN'::text) AND (operation_vehicle_id IS NOT NULL));


--
-- Name: ux_face_embedding_primary_active_per_source; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX ux_face_embedding_primary_active_per_source ON public.face_embedding USING btree (roster_student_id, embedding_source) WHERE ((is_primary = true) AND ((status)::text = 'ACTIVE'::text));


--
-- Name: attendance_records attendance_records_session_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.attendance_records
    ADD CONSTRAINT attendance_records_session_id_fkey FOREIGN KEY (session_id) REFERENCES public.attendance_sessions(id) ON DELETE CASCADE;


--
-- Name: ai_knowledge_chunk fk1le7clarhs3jftn79bgdreakt; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_knowledge_chunk
    ADD CONSTRAINT fk1le7clarhs3jftn79bgdreakt FOREIGN KEY (document_metadata_id) REFERENCES public.document_metadata(id);


--
-- Name: tour_package_images fk2a1efe2guo6mhpt4dvjuf2ynt; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tour_package_images
    ADD CONSTRAINT fk2a1efe2guo6mhpt4dvjuf2ynt FOREIGN KEY (tour_package_id) REFERENCES public.tour_packages(id);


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
-- Name: data_anonymization_requests fk34dvnn5u1kleeirx0xq2icehe; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.data_anonymization_requests
    ADD CONSTRAINT fk34dvnn5u1kleeirx0xq2icehe FOREIGN KEY (target_account_id) REFERENCES public.accounts(id);


--
-- Name: account_roles fk61h48dsir3h82pxbq3cwgp0ce; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.account_roles
    ADD CONSTRAINT fk61h48dsir3h82pxbq3cwgp0ce FOREIGN KEY (account_id) REFERENCES public.accounts(id);


--
-- Name: account_roles fk6r8nxkn3hctohyllteivfr5hy; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.account_roles
    ADD CONSTRAINT fk6r8nxkn3hctohyllteivfr5hy FOREIGN KEY (role_id) REFERENCES public.roles(id);


--
-- Name: user_profiles fk7rse0y5phghyswsenwd3p21xg; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.user_profiles
    ADD CONSTRAINT fk7rse0y5phghyswsenwd3p21xg FOREIGN KEY (school_id) REFERENCES public.schools(id);


--
-- Name: booking_roster_accompanying fk8bpr0iis67h3t4pkfyvgn40gq; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.booking_roster_accompanying
    ADD CONSTRAINT fk8bpr0iis67h3t4pkfyvgn40gq FOREIGN KEY (import_batch_id) REFERENCES public.roster_import_batches(id);


--
-- Name: transactions fk8mhtteatdgidlqoxpn7k0i1nf; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.transactions
    ADD CONSTRAINT fk8mhtteatdgidlqoxpn7k0i1nf FOREIGN KEY (contract_id) REFERENCES public.contracts(id);


--
-- Name: booking_roster_students fk9jied9qr2kntgvw6spr37v3ow; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.booking_roster_students
    ADD CONSTRAINT fk9jied9qr2kntgvw6spr37v3ow FOREIGN KEY (import_batch_id) REFERENCES public.roster_import_batches(id);


--
-- Name: tour_package_itinerary_item fk9syl94jmcmnmc8nyyvtuixig7; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tour_package_itinerary_item
    ADD CONSTRAINT fk9syl94jmcmnmc8nyyvtuixig7 FOREIGN KEY (activity_id) REFERENCES public.activity_templates(id);


--
-- Name: ai_knowledge_chunk fk_ai_knowledge_chunk_document_metadata; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_knowledge_chunk
    ADD CONSTRAINT fk_ai_knowledge_chunk_document_metadata FOREIGN KEY (document_metadata_id) REFERENCES public.document_metadata(id);


--
-- Name: tour_media fk_tour_media_operation_plan; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tour_media
    ADD CONSTRAINT fk_tour_media_operation_plan FOREIGN KEY (tour_id) REFERENCES public.operation_plans(id);


--
-- Name: data_anonymization_requests fkaqkjas10cd1f1ol31va3o77ps; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.data_anonymization_requests
    ADD CONSTRAINT fkaqkjas10cd1f1ol31va3o77ps FOREIGN KEY (requester_account_id) REFERENCES public.accounts(id);


--
-- Name: roster_import_batches fkb5a2mij9rd83wdk0qijuswlei; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.roster_import_batches
    ADD CONSTRAINT fkb5a2mij9rd83wdk0qijuswlei FOREIGN KEY (booking_id) REFERENCES public.bookings(id);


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
-- Name: booking_roster_accompanying fkdtch074b5d6l4wm516b1w8qm6; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.booking_roster_accompanying
    ADD CONSTRAINT fkdtch074b5d6l4wm516b1w8qm6 FOREIGN KEY (operation_plan_id) REFERENCES public.operation_plans(id);


--
-- Name: contracts fkedql6jmdb0su517s3bapsn70d; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.contracts
    ADD CONSTRAINT fkedql6jmdb0su517s3bapsn70d FOREIGN KEY (contract_template_id) REFERENCES public.contract_templates(id);


--
-- Name: notification_recipients fkiuf5qgbttjq6ry57u1dni7qn4; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.notification_recipients
    ADD CONSTRAINT fkiuf5qgbttjq6ry57u1dni7qn4 FOREIGN KEY (notification_id) REFERENCES public.notifications(id);


--
-- Name: user_profiles fkm9xh4i2a8u1nei2w5nlqrmb2g; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.user_profiles
    ADD CONSTRAINT fkm9xh4i2a8u1nei2w5nlqrmb2g FOREIGN KEY (account_id) REFERENCES public.accounts(id);


--
-- Name: school_representative_registration_requests fkpfahick0cgpl1ehkdsyyat7px; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.school_representative_registration_requests
    ADD CONSTRAINT fkpfahick0cgpl1ehkdsyyat7px FOREIGN KEY (profile_id) REFERENCES public.user_profiles(id);


--
-- Name: activity_templates fks7pao5nn914nrkh1enyh0pylp; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.activity_templates
    ADD CONSTRAINT fks7pao5nn914nrkh1enyh0pylp FOREIGN KEY (destination_id) REFERENCES public.destinations(id);


--
-- Name: booking_roster_students fksi51hdriioxkt1botstqal666; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.booking_roster_students
    ADD CONSTRAINT fksi51hdriioxkt1botstqal666 FOREIGN KEY (operation_plan_id) REFERENCES public.operation_plans(id);


--
-- PostgreSQL database dump complete
--

\unrestrict lPaCFe47xL2Qrae8c1kTFk3I113dfabTkZYOmYzlGVVxv7A1D6MswGpVtAG158Y

