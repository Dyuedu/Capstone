param(
  [ValidateSet("smoke", "load", "full", "web", "mobile", "webrtc", "all")]
  [string]$Suite = "smoke",
  [string]$BaseUrl = "http://localhost:18080",
  [string]$WebUrl = "http://localhost:5173",
  [string]$ReportDir = "07-Reports/non-functional"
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

function Run-K6($Script, $Name) {
  Require-Tool "k6"
  $summary = Join-Path $out "$Name-summary.json"
  $env:BASE_URL = $BaseUrl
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
    flutter build apk --debug --analyze-size | Tee-Object -FilePath "$out/mobile-build.log"
  } finally {
    Pop-Location
  }
}

function Run-WebRtc {
  Require-Tool "node"
  node "06-Testing/non-functional/webrtc/livekit-load-test.mjs" --api-url $BaseUrl --out "$out/webrtc-summary.json"
}

switch ($Suite) {
  "smoke" {
    Run-K6 "06-Testing/non-functional/k6/auth/smoke.test.js" "auth-smoke"
    Run-K6 "06-Testing/non-functional/k6/booking/smoke.test.js" "booking-smoke"
  }
  "load" {
    foreach ($item in @(
      "auth/load", "booking/load", "catalog/load", "operations/load",
      "tracking/load", "attendance/load", "media/load", "notification/load", "ai/load"
    )) {
      $parts = $item.Split("/")
      Run-K6 "06-Testing/non-functional/k6/$($parts[0])/$($parts[1]).test.js" "$($parts[0])-$($parts[1])"
    }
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
    Run-K6 "06-Testing/non-functional/k6/full-app/load.test.js" "full-app-load"
    Run-WebPerf
    Run-MobileNft
    Run-WebRtc
  }
}

node "06-Testing/non-functional/tools/summarize-nft.mjs" "$out"
Write-Host "Reports written to $out"
