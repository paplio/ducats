# ducats

Modular automated index options trading and research system with paper trading, strategy lab, and dashboard.

## Stack
- Backend: Python 3.11, FastAPI, SQLAlchemy, Pydantic
- UI: Next.js + TypeScript
- Runtime: Docker Compose (Postgres + API + Dashboard)

## Monorepo layout
- `apps/api`: trading backend, domain contracts, risk/execution engines, API routes
- `apps/dashboard`: minimalist control dashboard
- `docs`: blueprint, agent briefs, deployment guides
- `scripts/ops`: bootstrap/deploy/backup/restore scripts for always-on host

## Run locally (containerized, cross-platform)
Works on macOS/Windows/Linux with Docker Desktop.

```bash
cp .env.example .env
docker compose up -d --build
```

Dashboard:
```text
http://localhost:3000
```

API health check:
```bash
curl http://localhost:8000/health
```

## Run backend tests (local)

```bash
cd apps/api
python3 -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
pytest -q
ruff check src tests
mypy src
```

## Dashboard test

```bash
cd apps/dashboard
npm install
npm run test
npm run build
```

## Deploy on ROG Ally (Windows host)
PowerShell flow on Ally:

```powershell
.\scripts\ops\windows\bootstrap.ps1
.\scripts\ops\windows\deploy.ps1
```

Backup/restore:

```powershell
.\scripts\ops\windows\backup.ps1
.\scripts\ops\windows\restore.ps1 -BackupFile C:\path\to\backup.sql
```

Detailed guide: `docs/rog-ally-deployment.md`

## Deploy on Linux host

```bash
scripts/ops/bootstrap.sh
scripts/ops/deploy.sh
```

## Current vertical slice
- Paper broker executes a dummy order intent on startup.
- P&L is persisted in DB and exposed through `/api/overview`.
- Dashboard provides pages for overview, strategies, trades, lab, and settings.
