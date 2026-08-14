#!/usr/bin/env bash
set -euo pipefail

install="${INSTALL:-false}"

check_tool() {
  if command -v "$1" >/dev/null 2>&1; then
    echo "[OK] $1 -> $(command -v "$1")"
  else
    echo "[MISS] $1"
    return 1
  fi
}

missing=0
for tool in docker node npm flutter k6; do
  check_tool "$tool" || missing=1
done

if [[ "$install" == "true" ]] && ! command -v k6 >/dev/null 2>&1; then
  if command -v apt-get >/dev/null 2>&1; then
    sudo gpg -k >/dev/null 2>&1 || true
    curl -fsSL https://dl.k6.io/key.gpg | sudo gpg --dearmor -o /usr/share/keyrings/k6-archive-keyring.gpg
    echo "deb [signed-by=/usr/share/keyrings/k6-archive-keyring.gpg] https://dl.k6.io/deb stable main" | sudo tee /etc/apt/sources.list.d/k6.list
    sudo apt-get update
    sudo apt-get install -y k6
  else
    echo "Install k6 manually for this Linux distribution."
  fi
fi

(cd 06-Testing/non-functional/web && npm ci && npx playwright install chromium)

exit "$missing"
