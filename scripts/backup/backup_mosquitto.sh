#!/usr/bin/env bash
# =============================================================================
# backup_mosquitto.sh – Daily Mosquitto data & config backup
# =============================================================================
# Environment variables:
#   MOSQUITTO_DATA_DIR   Path to /mosquitto/data   (default: /mosquitto/data)
#   MOSQUITTO_CONF_DIR   Path to /mosquitto/config  (default: /mosquitto/config)
#   BACKUP_DIR           Local backup directory      (default: /var/backups/ventourkids/mosquitto)
#   RETAIN_DAYS          Days to retain backups      (default: 7)
#   S3_BUCKET            Optional S3 bucket for offsite upload
# =============================================================================
set -euo pipefail

MOSQUITTO_DATA_DIR="${MOSQUITTO_DATA_DIR:-/mosquitto/data}"
MOSQUITTO_CONF_DIR="${MOSQUITTO_CONF_DIR:-/mosquitto/config}"
BACKUP_DIR="${BACKUP_DIR:-/var/backups/ventourkids/mosquitto}"
RETAIN_DAYS="${RETAIN_DAYS:-7}"
S3_BUCKET="${S3_BUCKET:-}"

TIMESTAMP="$(date -u +%Y%m%dT%H%M%SZ)"
ARCHIVE="${BACKUP_DIR}/mosquitto_${TIMESTAMP}.tar.gz"

log() { echo "[$(date -u +%FT%TZ)] $*"; }

mkdir -p "${BACKUP_DIR}"
log "Starting Mosquitto backup → ${ARCHIVE}"

# ── Archive data + config ─────────────────────────────────────────────────────
tar -czf "${ARCHIVE}" \
  --ignore-failed-read \
  "${MOSQUITTO_DATA_DIR}" \
  "${MOSQUITTO_CONF_DIR}" \
  2>/dev/null || true

ARCHIVE_SIZE="$(du -sh "${ARCHIVE}" | cut -f1)"
log "Archive complete. Size: ${ARCHIVE_SIZE}"

# ── Verify ────────────────────────────────────────────────────────────────────
tar -tzf "${ARCHIVE}" > /dev/null
log "Archive integrity check passed"

# ── Optional S3 upload ────────────────────────────────────────────────────────
if [[ -n "${S3_BUCKET}" ]]; then
  S3_PATH="s3://${S3_BUCKET}/mosquitto/$(basename "${ARCHIVE}")"
  log "Uploading to ${S3_PATH} …"
  aws s3 cp "${ARCHIVE}" "${S3_PATH}" --storage-class STANDARD_IA
  log "S3 upload complete"
fi

# ── Retention cleanup ─────────────────────────────────────────────────────────
log "Removing Mosquitto backups older than ${RETAIN_DAYS} days …"
find "${BACKUP_DIR}" -maxdepth 1 -name 'mosquitto_*.tar.gz' -mtime +"${RETAIN_DAYS}" -print -delete

log "Mosquitto backup finished successfully"

# ── Prometheus push ────────────────────────────────────────────────────────────
if command -v curl &>/dev/null && [[ -n "${PUSHGATEWAY_URL:-}" ]]; then
  echo "tracking_mosquitto_backup_last_success_timestamp_seconds $(date +%s)" | \
    curl --silent --data-binary @- "${PUSHGATEWAY_URL}/metrics/job/mosquitto_backup" || true
fi
