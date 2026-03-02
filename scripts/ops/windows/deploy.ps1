param()

$ErrorActionPreference = "Stop"
$root = Resolve-Path (Join-Path $PSScriptRoot "..\..\..")
Set-Location $root

if (-not (Test-Path ".env")) {
  throw ".env is missing. Run scripts/ops/windows/bootstrap.ps1 first."
}

$envVars = @{}
Get-Content .env | ForEach-Object {
  if ($_ -match '^\s*#' -or $_ -match '^\s*$') { return }
  $pair = $_ -split '=', 2
  if ($pair.Length -eq 2) { $envVars[$pair[0]] = $pair[1] }
}

git pull --ff-only
docker compose pull
docker compose up -d --build

docker compose ps
$apiPort = if ($envVars.ContainsKey("API_PORT")) { $envVars["API_PORT"] } else { "8000" }
$dashPort = if ($envVars.ContainsKey("DASHBOARD_PORT")) { $envVars["DASHBOARD_PORT"] } else { "3000" }

$health = Invoke-WebRequest -UseBasicParsing -Uri "http://localhost:$apiPort/health"
if ($health.StatusCode -ne 200) {
  throw "API health check failed."
}

Write-Host "API healthy."
Write-Host "Dashboard: http://localhost:$dashPort"
Write-Host "LAN fallback: http://<ALLY_IP>:$dashPort"
Write-Host "mDNS (if Bonjour installed): http://rog-ally.local:$dashPort"
