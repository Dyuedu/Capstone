#!/bin/bash
set -euo pipefail

SQL_DIR="${SQL_REFERENCE_DIR:-/sql-reference}"

# Dump 0909 already contains most of V108–V114 and V116–V117 schema.
# Re-run only later / idempotent deltas so a fresh local DB matches current code.
# Do NOT run the whole V*.sql catalogue (older files are not safe on a live dump).
FILES=(
  "V109__settlement_appendix_html.sql"
  "V110__drop_contract_ocr_columns.sql"
  "V111__operation_checkpoint_destination_id.sql"
  "V113__tour_cancellations.sql"
  "V114__contracts_status_terminated.sql"
  "V115__enable_unaccent_extension.sql"
  "V116__restore_geofence_alert_types.sql"
  "V117__drop_unused_telemetry_columns.sql"
)

echo "[local-postgres] Applying sql-reference deltas after dump ..."

for name in "${FILES[@]}"; do
  path="$SQL_DIR/$name"
  if [ ! -f "$path" ]; then
    echo "[local-postgres] SKIP missing $name"
    continue
  fi
  echo "[local-postgres]   $name"
  psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" -f "$path"
done

echo "[local-postgres] sql-reference deltas complete."
