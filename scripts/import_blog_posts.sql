-- =============================================================================
-- VentourKids — Import Blog module (UC-PUB-05)
-- Source: entity BlogPost + V32__blog_posts.sql
-- Target: schema public (matches scripts/public_backup_local.sql)
-- Safe to re-run: IF NOT EXISTS / ON CONFLICT DO NOTHING
-- =============================================================================

BEGIN;

-- -----------------------------------------------------------------------------
-- 1. Table: public.blog_posts
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS public.blog_posts (
    id uuid NOT NULL,
    slug character varying(180) NOT NULL,
    title character varying(200) NOT NULL,
    excerpt character varying(500) NOT NULL,
    content text NOT NULL,
    cover_image_url character varying(1000),
    author_id uuid NOT NULL,
    author_name character varying(120) NOT NULL,
    category character varying(30) NOT NULL,
    status character varying(20) DEFAULT 'DRAFT'::character varying NOT NULL,
    published_at timestamp(6) with time zone,
    created_at timestamp(6) with time zone NOT NULL,
    updated_at timestamp(6) with time zone NOT NULL,
    CONSTRAINT blog_posts_pkey PRIMARY KEY (id),
    CONSTRAINT blog_posts_slug_key UNIQUE (slug),
    CONSTRAINT chk_blog_post_category CHECK (
        (category)::text = ANY (ARRAY[
            ('NEWS'::character varying)::text,
            ('ANNOUNCEMENT'::character varying)::text,
            ('POLICY_UPDATE'::character varying)::text,
            ('TOUR_STORY'::character varying)::text
        ])
    ),
    CONSTRAINT chk_blog_post_status CHECK (
        (status)::text = ANY (ARRAY[
            ('DRAFT'::character varying)::text,
            ('PUBLISHED'::character varying)::text,
            ('ARCHIVED'::character varying)::text
        ])
    ),
    CONSTRAINT chk_blog_post_published_at CHECK (
        ((status)::text <> 'PUBLISHED'::text) OR (published_at IS NOT NULL)
    )
);

-- -----------------------------------------------------------------------------
-- 2. Indexes
-- -----------------------------------------------------------------------------
CREATE INDEX IF NOT EXISTS idx_blog_posts_public
    ON public.blog_posts USING btree (status, published_at DESC);

CREATE INDEX IF NOT EXISTS idx_blog_posts_category
    ON public.blog_posts USING btree (category, status, published_at DESC);

CREATE INDEX IF NOT EXISTS idx_blog_posts_author
    ON public.blog_posts USING btree (author_id);

-- -----------------------------------------------------------------------------
-- 3. Foreign key → accounts
-- -----------------------------------------------------------------------------
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM pg_constraint
        WHERE conname = 'fk_blog_posts_author'
    ) THEN
        ALTER TABLE ONLY public.blog_posts
            ADD CONSTRAINT fk_blog_posts_author
            FOREIGN KEY (author_id) REFERENCES public.accounts(id);
    END IF;
END $$;

-- -----------------------------------------------------------------------------
-- 4. Permission BLOG_MANAGE (seed ADMIN)
-- -----------------------------------------------------------------------------
INSERT INTO public.permissions (id, code, name, description, created_at, updated_at)
VALUES (
    '10000000-0000-4000-8000-0000000000b1',
    'BLOG_MANAGE',
    'Manage blog',
    'Create, edit, publish and archive VentourKids blog posts',
    NOW(),
    NOW()
)
ON CONFLICT (code) DO NOTHING;

INSERT INTO public.role_permissions (role_id, permission_id, granted_at)
SELECT r.id, p.id, NOW()
FROM public.roles r
JOIN public.permissions p ON p.code = 'BLOG_MANAGE'
WHERE r.code = 'ADMIN'
ON CONFLICT (role_id, permission_id) DO NOTHING;

CREATE TABLE IF NOT EXISTS public.blog_media_assets (
    id UUID PRIMARY KEY,
    document_metadata_id UUID NOT NULL UNIQUE REFERENCES public.document_metadata(id),
    uploaded_by UUID NOT NULL REFERENCES public.accounts(id),
    media_type VARCHAR(20) NOT NULL CHECK (media_type IN ('IMAGE', 'VIDEO')),
    usage VARCHAR(20) NOT NULL CHECK (usage IN ('COVER', 'CONTENT')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_blog_media_assets_uploaded_by ON public.blog_media_assets(uploaded_by);
CREATE INDEX IF NOT EXISTS idx_blog_media_assets_created_at ON public.blog_media_assets(created_at DESC);

COMMIT;

-- -----------------------------------------------------------------------------
-- Verify (optional)
-- -----------------------------------------------------------------------------
-- SELECT to_regclass('public.blog_posts');
-- SELECT code, name FROM public.permissions WHERE code = 'BLOG_MANAGE';
-- SELECT r.code AS role, p.code AS permission
-- FROM public.role_permissions rp
-- JOIN public.roles r ON r.id = rp.role_id
-- JOIN public.permissions p ON p.id = rp.permission_id
-- WHERE p.code = 'BLOG_MANAGE';
