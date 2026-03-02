param(
  [Parameter(Mandatory = $true)]
  [string]$BackupFile
)

$ErrorActionPreference = "Stop"
$root = Resolve-Path (Join-Path $PSScriptRoot "..\..\..")
Set-Location $root

if (-not (Test-Path $BackupFile)) {
  throw "Backup file not found: $BackupFile"
}

$envVars = @{}
if (Test-Path ".env") {
  Get-Content .env | ForEach-Object {
    if ($_ -match '^\s*#' -or $_ -match '^\s*$') { return }
    $pair = $_ -split '=', 2
    if ($pair.Length -eq 2) { $envVars[$pair[0]] = $pair[1] }
  }
}

$user = if ($envVars.ContainsKey("POSTGRES_USER")) { $envVars["POSTGRES_USER"] } else { "ducats" }
$db = if ($envVars.ContainsKey("POSTGRES_DB")) { $envVars["POSTGRES_DB"] } else { "ducats" }

Get-Content -Raw $BackupFile | docker compose exec -T db psql -U $user -d $db
Write-Host "Restore completed from $BackupFile"
