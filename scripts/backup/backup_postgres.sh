#!/usr/bin/env bash
# =============================================================================
# backup_postgres.sh – Daily PostgreSQL backup with retention management
# =============================================================================
# Environment variables (set in .env or CI secrets):
#   PGHOST         PostgreSQL host         (default: localhost)
#   PGPORT         PostgreSQL port         (default: 5432)
#   PGUSER         Database user           (required)
#   PGPASSWORD     Database password       (required)
#   PGDATABASE     Database name           (required)
#   BACKUP_DIR     Local backup directory  (default: /var/backups/ventourkids/postgres)
#   RETAIN_DAYS    Days to retain backups  (default: 14)
#   S3_BUCKET      S3 bucket for offsite   (optional – skipped if empty)
#   ENCRYPT_KEY    GPG key fingerprint     (optional – skipped if empty)
# =============================================================================
set -euo pipefail

PGHOST="${PGHOST:-localhost}"
PGPORT="${PGPORT:-5432}"
PGUSER="${PGUSER:?PGUSER is required}"
PGDATABASE="${PGDATABASE:?PGDATABASE is required}"
BACKUP_DIR="${BACKUP_DIR:-/var/backups/ventourkids/postgres}"
RETAIN_DAYS="${RETAIN_DAYS:-14}"
S3_BUCKET="${S3_BUCKET:-}"
ENCRYPT_KEY="${ENCRYPT_KEY:-}"

TIMESTAMP="$(date -u +%Y%m%dT%H%M%SZ)"
FILENAME="ventourkids_${PGDATABASE}_${TIMESTAMP}.dump"
FILEPATH="${BACKUP_DIR}/${FILENAME}"

log() { echo "[$(date -u +%FT%TZ)] $*"; }

# ── Prepare ──────────────────────────────────────────────────────────────────
mkdir -p "${BACKUP_DIR}"
log "Starting PostgreSQL backup → ${FILEPATH}"

# ── Dump ─────────────────────────────────────────────────────────────────────
PGPASSWORD="${PGPASSWORD}" pg_dump \
  --host="${PGHOST}" \
  --port="${PGPORT}" \
  --username="${PGUSER}" \
  --format=custom \
  --compress=9 \
  --no-acl \
  --no-owner \
  "${PGDATABASE}" \
  --file="${FILEPATH}"

DUMP_SIZE="$(du -sh "${FILEPATH}" | cut -f1)"
log "Dump complete. Size: ${DUMP_SIZE}"

# ── Verify (quick restore-list check) ────────────────────────────────────────
PGPASSWORD="${PGPASSWORD}" pg_restore --list "${FILEPATH}" > /dev/null
log "pg_restore --list verification passed"

# ── Optional: Encrypt ─────────────────────────────────────────────────────────
if [[ -n "${ENCRYPT_KEY}" ]]; then
  log "Encrypting with GPG key: ${ENCRYPT_KEY}"
  gpg --batch --yes --recipient "${ENCRYPT_KEY}" --output "${FILEPATH}.gpg" --encrypt "${FILEPATH}"
  rm -f "${FILEPATH}"
  FILEPATH="${FILEPATH}.gpg"
  log "Encrypted → ${FILEPATH}"
fi

# ── Optional: Upload to S3 ────────────────────────────────────────────────────
if [[ -n "${S3_BUCKET}" ]]; then
  S3_PATH="s3://${S3_BUCKET}/postgres/$(basename "${FILEPATH}")"
  log "Uploading to ${S3_PATH} …"
  aws s3 cp "${FILEPATH}" "${S3_PATH}" --storage-class STANDARD_IA
  log "S3 upload complete"
fi

# ── Retention cleanup ─────────────────────────────────────────────────────────
log "Removing local backups older than ${RETAIN_DAYS} days …"
find "${BACKUP_DIR}" -maxdepth 1 -name 'ventourkids_*.dump*' -mtime +"${RETAIN_DAYS}" -print -delete

log "Backup job finished successfully"

# ── Prometheus push (optional) ────────────────────────────────────────────────
if command -v curl &>/dev/null && [[ -n "${PUSHGATEWAY_URL:-}" ]]; then
  echo "tracking_backup_last_success_timestamp_seconds $(date +%s)" | \
    curl --silent --data-binary @- "${PUSHGATEWAY_URL}/metrics/job/postgres_backup" || true
fi
