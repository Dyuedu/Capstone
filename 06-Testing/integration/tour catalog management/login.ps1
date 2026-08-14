# Tour Catalog — Login & save token to environment.json
# Usage:
#   .\login.ps1
#   .\login.ps1 -BaseUrl "http://localhost:8080"
#   .\login.ps1 -Identifier "admin.demo@seed.vn"
#
# After success, ACCESS_TOKEN / REFRESH_TOKEN are written into environment.json
# (Postman import) and process env for the current PowerShell session.

param(
    [string]$BaseUrl = "",
    [string]$Identifier = "",
    [string]$Password = "",
    [string]$DeviceId = "integration-test-cat"
)

$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
$envPath = Join-Path $root "environment.json"

if (-not (Test-Path $envPath)) {
    throw "Missing environment.json at $envPath"
}

$envDoc = Get-Content $envPath -Raw -Encoding UTF8 | ConvertFrom-Json

function Get-EnvValue([string]$key, [string]$fallback = "") {
    $item = $envDoc.values | Where-Object { $_.key -eq $key } | Select-Object -First 1
    if ($null -ne $item -and -not [string]::IsNullOrWhiteSpace([string]$item.value)) {
        return [string]$item.value
    }
    return $fallback
}

function Set-EnvValue([string]$key, [string]$value) {
    $item = $envDoc.values | Where-Object { $_.key -eq $key } | Select-Object -First 1
    if ($null -eq $item) {
        $envDoc.values += [pscustomobject]@{
            key     = $key
            value   = $value
            type    = "default"
            enabled = $true
        }
    }
    else {
        $item.value = $value
    }
}

if ([string]::IsNullOrWhiteSpace($BaseUrl)) { $BaseUrl = Get-EnvValue "BASE_URL" "http://localhost:18080" }
if ([string]::IsNullOrWhiteSpace($Identifier)) { $Identifier = Get-EnvValue "IDENTIFIER" "tm.seed@seed.vn" }
if ([string]::IsNullOrWhiteSpace($Password)) { $Password = Get-EnvValue "PASSWORD" "123456" }

$loginUrl = "$BaseUrl/api/v1/auth/login"
$bodyObj = @{
    identifier = $Identifier
    password   = $Password
    deviceId   = $DeviceId
}
$bodyJson = $bodyObj | ConvertTo-Json -Compress

Write-Host "POST $loginUrl"
Write-Host "identifier=$Identifier"

try {
    $response = Invoke-RestMethod -Method Post -Uri $loginUrl -ContentType "application/json" -Body $bodyJson
}
catch {
    Write-Error "Login failed: $($_.Exception.Message)"
    if ($_.ErrorDetails.Message) { Write-Host $_.ErrorDetails.Message }
    exit 1
}

if (-not $response.success) {
    Write-Error "Login response success=false: $($response.message)"
    exit 1
}

$access = [string]$response.data.accessToken
$refresh = [string]$response.data.refreshToken
$tokenType = if ($response.data.tokenType) { [string]$response.data.tokenType } else { "Bearer" }
$expiresIn = if ($null -ne $response.data.expiresIn) { [string]$response.data.expiresIn } else { "" }

if ([string]::IsNullOrWhiteSpace($access)) {
    Write-Error "No data.accessToken in response. Check API wrapper shape."
    $response | ConvertTo-Json -Depth 6 | Write-Host
    exit 1
}

Set-EnvValue "BASE_URL" $BaseUrl
Set-EnvValue "IDENTIFIER" $Identifier
Set-EnvValue "PASSWORD" $Password
Set-EnvValue "DEVICE_ID" $DeviceId
Set-EnvValue "ACCESS_TOKEN" $access
Set-EnvValue "REFRESH_TOKEN" $refresh
Set-EnvValue "TOKEN_TYPE" $tokenType
Set-EnvValue "EXPIRES_IN" $expiresIn

$envDoc | ConvertTo-Json -Depth 8 | Set-Content -Path $envPath -Encoding UTF8

# Current PowerShell session
$env:BASE_URL = $BaseUrl
$env:ACCESS_TOKEN = $access
$env:REFRESH_TOKEN = $refresh
$env:TOKEN_TYPE = $tokenType

# REST Client companion (Cursor / VS Code)
$httpEnvPath = Join-Path $root "http-client.env.json"
$httpEnv = @{
    local = @{
        BASE_URL        = $BaseUrl
        ACCESS_TOKEN    = $access
        REFRESH_TOKEN   = $refresh
        TOKEN_TYPE      = $tokenType
        IDENTIFIER      = $Identifier
        PASSWORD        = $Password
        DEVICE_ID       = $DeviceId
        DESTINATION_ID  = (Get-EnvValue "DESTINATION_ID" "")
        ACTIVITY_ID     = (Get-EnvValue "ACTIVITY_ID" "")
    }
}
$httpEnv | ConvertTo-Json -Depth 6 | Set-Content -Path $httpEnvPath -Encoding UTF8

Write-Host ""
Write-Host "OK - token saved to:"
Write-Host "  - environment.json"
Write-Host "  - http-client.env.json"
Write-Host "  - env:ACCESS_TOKEN (this PowerShell session)"
Write-Host ("  - prefix: {0}..." -f $access.Substring(0, [Math]::Min(24, $access.Length)))
Write-Host ""
Write-Host "Example next call:"
Write-Host ('  Invoke-RestMethod -Headers @{ Authorization = "Bearer $env:ACCESS_TOKEN" } `')
Write-Host ("    -Uri `"{0}/api/v1/destinations?page=0&size=20&status=ACTIVE`"" -f $BaseUrl)
