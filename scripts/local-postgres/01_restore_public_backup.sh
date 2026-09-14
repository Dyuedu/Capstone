#!/bin/bash
set -euo pipefail

DUMP="${DUMP_PATH:-/backup/public_backup_0909.sql}"

if [ ! -f "$DUMP" ]; then
  echo "[local-postgres] Missing dump: $DUMP" >&2
  exit 1
fi

echo "[local-postgres] Restoring $(basename "$DUMP") into ${POSTGRES_DB} ..."

# pg_dump 17.11 emits \restrict / \unrestrict; vanilla init also already has schema public.
sed -e '/^\\restrict /d' \
    -e '/^\\unrestrict /d' \
    -e '/^CREATE SCHEMA public;/d' \
    "$DUMP" \
  | psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB"

echo "[local-postgres] Restore complete."
