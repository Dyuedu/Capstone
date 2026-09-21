param(
  [ValidateSet("smoke", "perf", "load", "stress", "security", "full", "web", "mobile", "webrtc", "all")]
  [string]$Suite = "smoke",
  [string]$BaseUrl = "https://api.ventourkids.io.vn",
  [string]$WebUrl = "https://ventourkids.io.vn",
  [string]$ReportDir = "07-Reports/non-functional",
  [ValidateSet("performance", "report", "full", "stress")]
  [string]$Profile = "report"
)

$ErrorActionPreference = "Stop"
$root = Resolve-Path "."
$timestamp = Get-Date -Format "yyyyMMdd-HHmmss"
$out = Join-Path $root (Join-Path $ReportDir $timestamp)
New-Item -ItemType Directory -Force -Path $out | Out-Null

function Require-Tool($Name) {
  if (-not (Get-Command $Name -ErrorAction SilentlyContinue)) {
    throw "$Name is required. Run 06-Testing/non-functional/tools/install-nft-tools.ps1 first."
  }
}

function Run-K6($Script, $Name, $ExtraEnv = @{}) {
  Require-Tool "k6"
  $summary = Join-Path $out "$Name-summary.json"
  $env:BASE_URL = $BaseUrl
  $env:NFT_PROFILE = $Profile
  $env:SKIP_ACTUATOR = "1"
  if (-not $env:TEST_USER_IDENTIFIER) { $env:TEST_USER_IDENTIFIER = "admin@test.vn" }
  if (-not $env:TEST_USER_PASSWORD) { $env:TEST_USER_PASSWORD = "123456" }
  foreach ($k in $ExtraEnv.Keys) {
    Set-Item -Path "Env:$k" -Value $ExtraEnv[$k]
  }
  k6 run --summary-export $summary $Script | Tee-Object -FilePath (Join-Path $out "$Name.log")
}

function Run-WebPerf {
  Require-Tool "node"
  Push-Location "06-Testing/non-functional/web"
  try {
    if (-not (Test-Path "node_modules")) {
      npm ci
    }
    node web-performance.mjs --url $WebUrl --out "$out/web-performance.json"
  } finally {
    Pop-Location
  }
}

function Run-MobileNft {
  Require-Tool "flutter"
  Push-Location "05-Development/ventourkid-mobile"
  try {
    flutter analyze --no-fatal-infos | Tee-Object -FilePath "$out/mobile-analyze.log"
    flutter test --coverage | Tee-Object -FilePath "$out/mobile-test.log"
    flutter build apk --release --analyze-size | Tee-Object -FilePath "$out/mobile-build.log"
  } finally {
    Pop-Location
  }
}

function Run-WebRtc {
  Require-Tool "node"
  node "06-Testing/non-functional/webrtc/livekit-load-test.mjs" --api-url $BaseUrl --out "$out/webrtc-summary.json"
}

$loadScripts = @(
  "auth/load", "booking/load", "catalog/load", "operations/load",
  "tracking/load", "attendance/load", "media/load", "notification/load", "ai/load", "admin/load"
)

switch ($Suite) {
  "smoke" {
    Run-K6 "06-Testing/non-functional/k6/auth/smoke.test.js" "auth-smoke"
    Run-K6 "06-Testing/non-functional/k6/booking/smoke.test.js" "booking-smoke"
  }
  "perf" {
    $env:NFT_PROFILE = "performance"
    $Profile = "performance"
    foreach ($item in $loadScripts) {
      $parts = $item.Split("/")
      Run-K6 "06-Testing/non-functional/k6/$($parts[0])/$($parts[1]).test.js" "$($parts[0])-perf"
    }
  }
  "load" {
    foreach ($item in $loadScripts) {
      $parts = $item.Split("/")
      Run-K6 "06-Testing/non-functional/k6/$($parts[0])/$($parts[1]).test.js" "$($parts[0])-$($parts[1])"
    }
    Run-K6 "06-Testing/non-functional/k6/full-app/load.test.js" "full-app-load"
  }
  "stress" {
    $env:NFT_PROFILE = "stress"
    $Profile = "stress"
    Run-K6 "06-Testing/non-functional/k6/auth/stress.test.js" "auth-stress"
    Run-K6 "06-Testing/non-functional/k6/tracking/load.test.js" "tracking-stress"
    Run-K6 "06-Testing/non-functional/k6/notification/load.test.js" "notification-stress"
    Run-K6 "06-Testing/non-functional/k6/catalog/load.test.js" "catalog-stress"
    Run-K6 "06-Testing/non-functional/scalability/db-pool-stress.test.js" "db-pool-stress"
    Run-K6 "06-Testing/non-functional/reliability/spike.test.js" "tracking-spike"
  }
  "security" {
    Run-K6 "06-Testing/non-functional/k6/security/jwt.test.js" "sec-jwt"
    Run-K6 "06-Testing/non-functional/k6/security/public-pii.test.js" "sec-pii"
    Run-K6 "06-Testing/non-functional/k6/security/tracking-authz.test.js" "sec-tracking"
    Run-K6 "06-Testing/non-functional/k6/security/rbac.test.js" "sec-rbac"
    Run-K6 "06-Testing/non-functional/k6/security/idor.test.js" "sec-idor"
    Write-Host "Rate-limit last so it does not lock the admin account."
    Run-K6 "06-Testing/non-functional/k6/security/rate-limit.test.js" "sec-rate-limit"
  }
  "full" {
    Run-K6 "06-Testing/non-functional/k6/full-app/load.test.js" "full-app-load"
    Run-K6 "06-Testing/non-functional/k6/soak.test.js" "soak"
  }
  "web" { Run-WebPerf }
  "mobile" { Run-MobileNft }
  "webrtc" { Run-WebRtc }
  "all" {
    Run-K6 "06-Testing/non-functional/k6/auth/smoke.test.js" "auth-smoke"
    Run-K6 "06-Testing/non-functional/k6/security/jwt.test.js" "sec-jwt"
    $env:NFT_PROFILE = "performance"
    $Profile = "performance"
    Run-K6 "06-Testing/non-functional/k6/auth/load.test.js" "auth-perf"
    $env:NFT_PROFILE = "report"
    $Profile = "report"
    Run-K6 "06-Testing/non-functional/k6/full-app/load.test.js" "full-app-load"
  }
}

if (Get-Command node -ErrorAction SilentlyContinue) {
  node "06-Testing/non-functional/tools/summarize-nft.mjs" "$out"
}
Write-Host "Reports written to $out"
