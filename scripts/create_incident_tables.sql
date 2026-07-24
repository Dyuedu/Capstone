-- SQL Script tạo bảng cho Module Incident (Epic 17)
-- Viết theo format chuẩn PostgreSQL của public_backup.sql

-- 1. Bảng incident_reports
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
    updated_at timestamp with time zone NOT NULL
);

ALTER TABLE ONLY public.incident_reports
    ADD CONSTRAINT incident_reports_pkey PRIMARY KEY (id);

CREATE INDEX idx_incident_reports_tour_id ON public.incident_reports USING btree (tour_id, created_at DESC);
CREATE INDEX idx_incident_reports_status ON public.incident_reports USING btree (status, created_at DESC);
CREATE INDEX idx_incident_reports_open_created ON public.incident_reports USING btree (status, created_at) WHERE ((status)::text = 'OPEN'::text);
CREATE INDEX idx_incident_reports_reporter ON public.incident_reports USING btree (reporter_id, created_at DESC);


-- 2. Bảng incident_evidences
CREATE TABLE public.incident_evidences (
    id uuid NOT NULL,
    incident_id uuid NOT NULL,
    
    evidence_type character varying(30) NOT NULL,
    file_url character varying(1000),
    note_content text,
    description character varying(500),
    
    uploaded_by uuid NOT NULL,
    uploaded_at timestamp with time zone NOT NULL
);

ALTER TABLE ONLY public.incident_evidences
    ADD CONSTRAINT incident_evidences_pkey PRIMARY KEY (id);

CREATE INDEX idx_incident_evidences_incident_id ON public.incident_evidences USING btree (incident_id, uploaded_at);


-- 3. Comments (Tùy chọn)
COMMENT ON TABLE public.incident_reports IS 'Incident reports created during field operations (Epic 17). Records are never deleted (BR-58).';
COMMENT ON COLUMN public.incident_reports.affected_student_ids IS 'JSON array of student account UUIDs. Cross-context soft reference (ADR-02).';
COMMENT ON COLUMN public.incident_reports.last_tracker_snapshot IS 'JSON snapshot of last tracker telemetry for LOST_STUDENT incidents (UC-EMG-01).';
COMMENT ON COLUMN public.incident_reports.is_offline_created IS 'True when submitted from offline mode (FR-21, BR-85). Allows audit of sync delay.';
COMMENT ON TABLE public.incident_evidences IS 'Evidence attachments for incident reports (UC-INC-02, BR-59). Never deleted.';
