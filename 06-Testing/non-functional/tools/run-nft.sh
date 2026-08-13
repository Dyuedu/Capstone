#!/usr/bin/env bash
set -euo pipefail

suite="${1:-smoke}"
base_url="${BASE_URL:-http://localhost:18080}"
web_url="${WEB_URL:-http://localhost:5173}"
report_root="${REPORT_DIR:-07-Reports/non-functional}"
timestamp="$(date +%Y%m%d-%H%M%S)"
out="$(pwd)/$report_root/$timestamp"
mkdir -p "$out"

require_tool() {
  command -v "$1" >/dev/null 2>&1 || {
    echo "$1 is required. Run 06-Testing/non-functional/tools/install-nft-tools.sh first." >&2
    exit 1
  }
}

run_k6() {
  local script="$1"
  local name="$2"
  require_tool k6
  BASE_URL="$base_url" k6 run --summary-export "$out/$name-summary.json" "$script" | tee "$out/$name.log"
}

run_web() {
  require_tool node
  (
    cd 06-Testing/non-functional/web
    if [[ ! -d node_modules ]]; then
      npm ci
    fi
    node web-performance.mjs --url "$web_url" --out "$out/web-performance.json"
  )
}

run_mobile() {
  require_tool flutter
  (
    cd 05-Development/ventourkid-mobile
    flutter analyze --no-fatal-infos | tee "$out/mobile-analyze.log"
    flutter test --coverage | tee "$out/mobile-test.log"
    flutter build apk --debug --analyze-size | tee "$out/mobile-build.log"
  )
}

run_webrtc() {
  require_tool node
  node 06-Testing/non-functional/webrtc/livekit-load-test.mjs --api-url "$base_url" --out "$out/webrtc-summary.json"
}

case "$suite" in
  smoke)
    run_k6 "06-Testing/non-functional/k6/auth/smoke.test.js" "auth-smoke"
    run_k6 "06-Testing/non-functional/k6/booking/smoke.test.js" "booking-smoke"
    ;;
  load)
    for item in auth/load booking/load catalog/load operations/load tracking/load attendance/load media/load notification/load ai/load; do
      domain="${item%/*}"
      script="${item#*/}"
      run_k6 "06-Testing/non-functional/k6/$domain/$script.test.js" "$domain-$script"
    done
    ;;
  full)
    run_k6 "06-Testing/non-functional/k6/full-app/load.test.js" "full-app-load"
    run_k6 "06-Testing/non-functional/k6/soak.test.js" "soak"
    ;;
  web)
    run_web
    ;;
  mobile)
    run_mobile
    ;;
  webrtc)
    run_webrtc
    ;;
  all)
    run_k6 "06-Testing/non-functional/k6/auth/smoke.test.js" "auth-smoke"
    run_k6 "06-Testing/non-functional/k6/full-app/load.test.js" "full-app-load"
    run_web
    run_mobile
    run_webrtc
    ;;
  *)
    echo "Usage: $0 [smoke|load|full|web|mobile|webrtc|all]" >&2
    exit 2
    ;;
esac

node 06-Testing/non-functional/tools/summarize-nft.mjs "$out"
echo "Reports written to $out"
