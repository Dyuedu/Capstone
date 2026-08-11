#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${BASE_URL:-http://localhost:18080}"
API_BASE="$BASE_URL/api/v1"
IDENTIFIER="${TEST_USER_IDENTIFIER:-${TEST_USER_EMAIL:-loadtest@ventourkids.local}}"
ATTEMPTS="${ATTEMPTS:-25}"

echo "[RateLimit] Sending $ATTEMPTS bad login attempts for $IDENTIFIER"
for i in $(seq 1 "$ATTEMPTS"); do
  code="$(curl -sS -o /tmp/ventourkids-rate-limit.out -w "%{http_code}" \
    -X POST "$API_BASE/auth/login" \
    -H "Content-Type: application/json" \
    -d "{\"identifier\":\"$IDENTIFIER\",\"password\":\"wrong-password-$i\",\"deviceId\":\"rate-limit-test\"}")"
  printf "%s " "$code"
done
echo

echo "[RateLimit] Expect at least one 429 after threshold is exceeded."
