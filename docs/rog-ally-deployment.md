# ROG Ally Deployment Guide

This project is designed for development on macOS and runtime on a docked ROG Ally using Docker Desktop.

## What can be done from the Mac vs the Ally
- Mac: code, tests, commits, pushes, and deployment artifact preparation.
- ROG Ally: actual container runtime (`docker compose up`), health checks, and service operations.

Without remote shell access to the Ally, deployment execution itself must be run on the Ally.

## One-time setup on ROG Ally (Windows)
1. Install Docker Desktop and enable Docker Compose.
2. Install Git and clone the repo.
3. Open PowerShell in the repo and run:
   ```powershell
   .\scripts\ops\windows\bootstrap.ps1
   ```
4. Edit `.env` and set secure values:
   - `POSTGRES_PASSWORD`
   - `DUCATS_DATABASE_URL`

## Deploy / update on ROG Ally
```powershell
.\scripts\ops\windows\deploy.ps1
```

This pulls latest code, rebuilds services, starts containers, and checks API health.

## Backup and restore (ROG Ally)
Backup:
```powershell
.\scripts\ops\windows\backup.ps1
```

Restore:
```powershell
.\scripts\ops\windows\restore.ps1 -BackupFile C:\path\to\ducats_YYYYMMDD_HHMMSS.sql
```

## Linux host equivalents
If you run on Linux instead of Windows:
- `scripts/ops/bootstrap.sh`
- `scripts/ops/deploy.sh`
- `scripts/ops/backup.sh`
- `scripts/ops/restore.sh`

## LAN access from MacBook
Use one of:
- `http://<ALLY_IP>:3000` (reliable fallback)
- `http://rog-ally.local:3000` only if mDNS/Bonjour is configured on both devices.

## Auto-restart behavior
`docker-compose.yml` uses `restart: unless-stopped`, so services restart after reboots while Docker Desktop is running.
