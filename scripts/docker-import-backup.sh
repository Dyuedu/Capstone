#!/bin/bash
# Restore a VentourKids public_backup_*.sql dump into the compose Postgres service.
# Expects extensions.vector already installed (see 00_prepare_extensions.sql).
set -euo pipefail

BACKUP_PATH="${BACKUP_PATH:-/backup/dump.sql}"
APPLY_SQL_REFERENCE="${APPLY_SQL_REFERENCE:-0}"

export PGPASSWORD="${POSTGRES_PASSWORD:?POSTGRES_PASSWORD is required}"

psql_cmd() {
  psql -h "$PGHOST" -p "$PGPORT" -U "$POSTGRES_USER" -d "$POSTGRES_DB" "$@"
}

echo "Waiting for PostgreSQL..."
until pg_isready -h "$PGHOST" -p "$PGPORT" -U "$POSTGRES_USER" -d "$POSTGRES_DB" >/dev/null 2>&1; do
  sleep 2
done

echo "Ensuring schema extensions + vector extension..."
psql_cmd -v ON_ERROR_STOP=1 <<'SQL'
CREATE SCHEMA IF NOT EXISTS extensions;
CREATE EXTENSION IF NOT EXISTS vector WITH SCHEMA extensions;
GRANT USAGE ON SCHEMA extensions TO PUBLIC;
SQL

already="$(psql_cmd -tAc "SELECT CASE WHEN to_regclass('public.accounts') IS NOT NULL THEN 'yes' ELSE 'no' END")"
if [[ "$already" == "yes" ]]; then
  echo "public.accounts already exists — skipping dump restore (use: docker compose -f docker-compose.import-backup.yml down -v)."
else
  if [[ ! -f "$BACKUP_PATH" ]]; then
    echo "ERROR: backup file not found: $BACKUP_PATH" >&2
    exit 1
  fi
  echo "Importing $BACKUP_PATH ..."
  # Dump may error on "CREATE SCHEMA public" (already exists); keep going and verify below.
  psql_cmd -v ON_ERROR_STOP=0 -f "$BACKUP_PATH"
  echo "Dump finished."
fi

echo "Verifying critical objects..."
psql_cmd -v ON_ERROR_STOP=1 <<'SQL'
DO $$
BEGIN
  IF to_regclass('public.accounts') IS NULL THEN
    RAISE EXCEPTION 'public.accounts missing after restore';
  END IF;
  IF to_regclass('public.face_embedding') IS NULL THEN
    RAISE EXCEPTION 'public.face_embedding missing — extensions.vector was not available during CREATE TABLE';
  END IF;
END $$;
SELECT
  (SELECT count(*) FROM public.accounts) AS accounts,
  (SELECT count(*) FROM public.face_embedding) AS face_embeddings;
SQL

if [[ "$APPLY_SQL_REFERENCE" == "1" ]]; then
  if [[ -d /sql-reference ]]; then
    echo "Applying /sql-reference/*.sql (best-effort; many may already exist in the dump)..."
    shopt -s nullglob
    for sql_file in /sql-reference/*.sql; do
      echo "  -> $sql_file"
      psql_cmd -v ON_ERROR_STOP=0 -f "$sql_file" >/dev/null || true
    done
  else
    echo "APPLY_SQL_REFERENCE=1 but /sql-reference is not mounted; skipping."
  fi
fi

echo "Database import completed successfully."
