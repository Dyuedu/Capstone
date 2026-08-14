#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${BASE_URL:-http://localhost:18080}"
API_BASE="$BASE_URL/api/v1"

echo "[JWT] Missing token must be rejected"
curl -sS -o /tmp/ventourkids-jwt-missing.out -w "%{http_code}\n" "$API_BASE/auth/session" | grep -E '401|403'

echo "[JWT] Malformed token must be rejected"
curl -sS -o /tmp/ventourkids-jwt-malformed.out -w "%{http_code}\n" \
  -H "Authorization: Bearer not.a.valid.jwt" \
  "$API_BASE/auth/session" | grep -E '401|403'

if [[ -n "${ACCESS_TOKEN:-}" ]]; then
  echo "[JWT] Valid token should access session"
  curl -fsS -H "Authorization: Bearer $ACCESS_TOKEN" "$API_BASE/auth/session" >/tmp/ventourkids-jwt-valid.out
fi

echo "[JWT] Done"
