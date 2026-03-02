param()

$ErrorActionPreference = "Stop"
$root = Resolve-Path (Join-Path $PSScriptRoot "..\..\..")
Set-Location $root

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
  throw "Docker Desktop is required on the ROG Ally."
}

try {
  docker compose version | Out-Null
} catch {
  throw "Docker Compose plugin is required."
}

if (-not (Test-Path ".env")) {
  Copy-Item ".env.example" ".env"
  Write-Host "Created .env from .env.example. Update secrets before live deployment."
}

New-Item -ItemType Directory -Force -Path "$HOME\ducats-data\backups" | Out-Null
New-Item -ItemType Directory -Force -Path "$HOME\ducats-data\logs" | Out-Null
Write-Host "Bootstrap complete at $root"
