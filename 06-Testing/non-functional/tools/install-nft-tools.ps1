param(
  [switch]$Install,
  [switch]$SkipBrowserInstall
)

$ErrorActionPreference = "Stop"

function Test-Tool($Name) {
  $cmd = Get-Command $Name -ErrorAction SilentlyContinue
  if ($cmd) {
    Write-Host "[OK] $Name -> $($cmd.Source)"
    return $true
  }
  Write-Host "[MISS] $Name"
  return $false
}

$missing = @()
foreach ($tool in @("docker", "node", "npm", "flutter", "k6")) {
  if (-not (Test-Tool $tool)) {
    $missing += $tool
  }
}

if ($Install) {
  if ($missing -contains "k6") {
    if (Get-Command winget -ErrorAction SilentlyContinue) {
      winget install --id k6.k6 --exact --accept-package-agreements --accept-source-agreements
    } elseif (Get-Command choco -ErrorAction SilentlyContinue) {
      choco install k6 -y
    } else {
      Write-Warning "Install k6 manually: https://k6.io/docs/get-started/installation/"
    }
  }

  if ($missing -contains "docker") {
    Write-Warning "Install Docker Desktop manually, then restart this shell."
  }

  if ($missing -contains "flutter") {
    Write-Warning "Install Flutter SDK manually, then run 'flutter doctor'."
  }
}

if (-not $SkipBrowserInstall) {
  Push-Location "06-Testing/non-functional/web"
  try {
    npm ci
    npx playwright install chromium
  } finally {
    Pop-Location
  }
}

Write-Host "Tool check complete. Re-run with -Install to install k6 when winget/choco is available."
