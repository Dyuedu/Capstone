#!/usr/bin/env bash
set -euo pipefail

TARGET="${TARGET:-http://host.docker.internal:18080}"
REPORT_DIR="${REPORT_DIR:-$(pwd)/06-Testing/non-functional/security/reports}"
mkdir -p "$REPORT_DIR"

docker run --rm \
  -v "$REPORT_DIR:/zap/wrk:rw" \
  owasp/zap2docker-stable zap-baseline.py \
  -t "$TARGET" \
  -r zap-baseline.html \
  -J zap-baseline.json \
  -w zap-baseline.md \
  -I

echo "ZAP reports written to $REPORT_DIR"
