-- Supabase-style dumps (public_backup_*.sql) type columns as extensions.vector.
-- Install pgvector into schema "extensions" before restore, not public.
CREATE SCHEMA IF NOT EXISTS extensions;
CREATE EXTENSION IF NOT EXISTS vector WITH SCHEMA extensions;
GRANT USAGE ON SCHEMA extensions TO PUBLIC;
