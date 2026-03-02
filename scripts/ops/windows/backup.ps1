param()

$ErrorActionPreference = "Stop"
$root = Resolve-Path (Join-Path $PSScriptRoot "..\..\..")
Set-Location $root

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

$backupDir = if ($env:BACKUP_DIR) { $env:BACKUP_DIR } else { "$HOME\ducats-data\backups" }
New-Item -ItemType Directory -Force -Path $backupDir | Out-Null
$stamp = Get-Date -Format "yyyyMMdd_HHmmss"
$outFile = Join-Path $backupDir "ducats_$stamp.sql"

$dump = docker compose exec -T db pg_dump -U $user -d $db
$dump | Set-Content -Path $outFile
Write-Host "Backup created: $outFile"
