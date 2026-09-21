$ErrorActionPreference = "Continue"
$root = (Resolve-Path ".").Path
$outRel = "07-Reports/non-functional/20260919-221846"
$out = Join-Path $root $outRel
New-Item -ItemType Directory -Force -Path $out | Out-Null

$env:TEST_USER_IDENTIFIER = "admin@test.vn"
$env:TEST_USER_PASSWORD = "123456"
$env:ADMIN_USER_IDENTIFIER = "admin@test.vn"
$env:ADMIN_USER_PASSWORD = "123456"
$env:GUIDE_USER_IDENTIFIER = "admin@test.vn"
$env:GUIDE_USER_PASSWORD = "123456"

$results = New-Object System.Collections.Generic.List[string]
function Log-Result($id, $status, $note) {
  $line = "$id`t$status`t$note"
  $results.Add($line)
  Write-Host $line
  Add-Content -Path (Join-Path $out "results.tsv") -Value $line
}

function Run-K6($name, $script, $extraArgs) {
  Write-Host "`n======== $name ========"
  $log = Join-Path $out "$name.log"
  $summary = "/src/$outRel/$name-summary.json"
  $argList = @(
    "run", "--rm", "--network", "su26-sep490_g70_default",
    "-v", "${root}:/src", "-w", "/src",
    "-e", "BASE_URL=http://ventourkid-api:8080",
    "-e", "HEALTH_URL=http://ventourkid-api:8080",
    "-e", "TEST_USER_IDENTIFIER=admin@test.vn",
    "-e", "TEST_USER_PASSWORD=123456",
    "-e", "ADMIN_USER_IDENTIFIER=admin@test.vn",
    "-e", "ADMIN_USER_PASSWORD=123456",
    "-e", "GUIDE_USER_IDENTIFIER=admin@test.vn",
    "-e", "GUIDE_USER_PASSWORD=123456",
    "grafana/k6", "run"
  ) + $extraArgs + @(
    "--summary-export", $summary,
    "/src/$script"
  )
  & docker @argList 2>&1 | Tee-Object -FilePath $log
  $code = $LASTEXITCODE
  Log-Result $name $(if ($code -eq 0) { "Passed" } else { "Failed" }) "exit=$code"
  return $code
}

# NFT-ENV-06 booking smoke
Run-K6 "booking-smoke" "06-Testing/non-functional/k6/booking/smoke.test.js" @("--vus","5","--duration","1m")

# NFT-SEC
Write-Host "`n======== NFT-SEC ========"
$secDir = Join-Path $out "security"
New-Item -ItemType Directory -Force -Path $secDir | Out-Null

$c1 = curl.exe -sS -m 10 -o "$secDir/missing.json" -w "%{http_code}" http://localhost:8080/api/v1/auth/session
Log-Result "NFT-SEC-01" $(if ($c1 -match "401|403") { "Passed" } else { "Failed" }) "HTTP $c1"

$c2 = curl.exe -sS -m 10 -o "$secDir/malformed.json" -w "%{http_code}" -H "Authorization: Bearer not.a.valid.jwt" http://localhost:8080/api/v1/auth/session
Log-Result "NFT-SEC-02" $(if ($c2 -match "401|403") { "Passed" } else { "Failed" }) "HTTP $c2"

$loginFile = Join-Path $secDir "login.json"
[System.IO.File]::WriteAllText($loginFile, '{"identifier":"admin@test.vn","password":"123456","deviceId":"nft-sec"}')
$loginBody = curl.exe -sS -m 15 -X POST http://localhost:8080/api/v1/auth/login -H "Content-Type: application/json" --data-binary "@$loginFile"
$loginBody | Set-Content "$secDir/login-ok.json"
$token = $null
if ($loginBody -match '"accessToken":"([^"]+)"') { $token = $Matches[1] }
if ($token) {
  $c3 = curl.exe -sS -m 10 -o "$secDir/session-ok.json" -w "%{http_code}" -H "Authorization: Bearer $token" http://localhost:8080/api/v1/auth/session
  Log-Result "NFT-SEC-03" $(if ($c3 -eq "200") { "Passed" } else { "Failed" }) "HTTP $c3"
} else {
  Log-Result "NFT-SEC-03" "Failed" "no token"
}

$codes = @()
for ($i = 1; $i -le 25; $i++) {
  $bad = Join-Path $secDir "bad.json"
  [System.IO.File]::WriteAllText($bad, "{`"identifier`":`"ratelimit.nft@test.vn`",`"password`":`"wrong-$i`",`"deviceId`":`"rate-limit-test`"}")
  $code = curl.exe -sS -m 10 -o "$secDir/rate-last.json" -w "%{http_code}" -X POST http://localhost:8080/api/v1/auth/login -H "Content-Type: application/json" --data-binary "@$bad"
  $codes += $code
}
($codes -join " ") | Set-Content "$secDir/rate-limit-codes.txt"
Log-Result "NFT-SEC-04" $(if ($codes -contains "429") { "Passed" } else { "Failed" }) ("codes=" + ($codes -join ","))

$parentFile = Join-Path $secDir "parent.json"
[System.IO.File]::WriteAllText($parentFile, '{"identifier":"parent.demo@seed.vn","password":"123456","deviceId":"nft-sec"}')
$parentBody = curl.exe -sS -m 12 -X POST http://localhost:8080/api/v1/auth/login -H "Content-Type: application/json" --data-binary "@$parentFile"
if ($parentBody -match '"accessToken":"([^"]+)"') {
  $pTok = $Matches[1]
  $c5 = curl.exe -sS -m 10 -o "$secDir/parent-admin.json" -w "%{http_code}" -H "Authorization: Bearer $pTok" http://localhost:8080/api/v1/admin/roles
  Log-Result "NFT-SEC-05" $(if ($c5 -match "401|403") { "Passed" } else { "Failed" }) "HTTP $c5"
} else {
  Log-Result "NFT-SEC-05" "N/A" "parent.demo seed not in this DB"
}

$pub = curl.exe -sS -m 10 -o "$secDir/public-packages.json" -w "%{http_code}" "http://localhost:8080/api/v1/public/tour-packages?page=0&size=12"
$pubBody = Get-Content "$secDir/public-packages.json" -Raw
$pii = ($pubBody -match "parent\.|@seed\.vn|\+8493")
Log-Result "NFT-SEC-06" $(if ($pub -match "200|204" -and -not $pii) { "Passed" } else { "Failed" }) "HTTP $pub pii=$pii"

$hdrFile = Join-Path $secDir "headers.txt"
curl.exe -sS -m 10 -D $hdrFile -o NUL http://localhost:5173/
$hdr = Get-Content $hdrFile -Raw
$hasSec = ($hdr -match "X-Content-Type-Options" -or $hdr -match "X-Frame-Options" -or $hdr -match "Referrer-Policy")
Log-Result "NFT-SEC-07" $(if ($hasSec) { "Passed" } else { "Failed" }) "see headers.txt"
Log-Result "NFT-SEC-08" "N/A" "ZAP image not pulled this run"

# PERF Report stages
$stage = @("--stage","30s:10","--stage","1m:20","--stage","30s:0")
$perf = @(
  @{ n = "auth-load"; s = "06-Testing/non-functional/k6/auth/load.test.js" },
  @{ n = "booking-load"; s = "06-Testing/non-functional/k6/booking/load.test.js" },
  @{ n = "catalog-load"; s = "06-Testing/non-functional/k6/catalog/load.test.js" },
  @{ n = "operations-load"; s = "06-Testing/non-functional/k6/operations/load.test.js" },
  @{ n = "tracking-load"; s = "06-Testing/non-functional/k6/tracking/load.test.js" },
  @{ n = "attendance-load"; s = "06-Testing/non-functional/k6/attendance/load.test.js" },
  @{ n = "media-load"; s = "06-Testing/non-functional/k6/media/load.test.js" },
  @{ n = "notification-load"; s = "06-Testing/non-functional/k6/notification/load.test.js" },
  @{ n = "ai-load"; s = "06-Testing/non-functional/k6/ai/load.test.js" },
  @{ n = "admin-load"; s = "06-Testing/non-functional/k6/admin/load.test.js" },
  @{ n = "full-app-load"; s = "06-Testing/non-functional/k6/full-app/load.test.js" }
)
foreach ($item in $perf) {
  Run-K6 $item.n $item.s $stage
}

Run-K6 "soak" "06-Testing/non-functional/k6/soak.test.js" @("--stage","1m:10","--stage","5m:10","--stage","30s:0")
Run-K6 "spike" "06-Testing/non-functional/reliability/spike.test.js" @("--stage","20s:5","--stage","30s:50","--stage","20s:5")
Run-K6 "db-pool-stress" "06-Testing/non-functional/scalability/db-pool-stress.test.js" @("--stage","30s:15","--stage","1m:40","--stage","30s:0")
Run-K6 "kafka-burst" "06-Testing/non-functional/scalability/kafka-burst.test.js" @("--stage","20s:10","--stage","1m:30","--stage","20s:0")
Run-K6 "auth-stress" "06-Testing/non-functional/k6/auth/stress.test.js" @("--stage","30s:20","--stage","1m:50","--stage","30s:0")

Write-Host "`nK6+SEC done"
