#!/bin/bash
# Optional: apply Flyway-style SQL under /sql-reference after a dump restore.
# Prefer APPLY_SQL_REFERENCE=1 on postgres-restore (see IMPORT_BACKUP.md).
set -euo pipefail

export PGPASSWORD="${POSTGRES_PASSWORD:?POSTGRES_PASSWORD is required}"

PSQL=(psql -U "$POSTGRES_USER" -d "$POSTGRES_DB")
if [[ -n "${PGHOST:-}" ]]; then
  PSQL+=(-h "$PGHOST" -p "${PGPORT:-5432}")
fi

echo "Applying SQL references from /sql-reference (best-effort)..."
shopt -s nullglob
for sql_file in /sql-reference/*.sql; do
  echo "Applying $sql_file..."
  "${PSQL[@]}" -v ON_ERROR_STOP=0 -f "$sql_file" || true
done
echo "SQL reference pass finished."
