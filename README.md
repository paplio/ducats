# ducats

Modular automated index options trading and research system with paper trading, strategy lab, and dashboard.

## Stack
- Backend: Python 3.11, FastAPI, SQLAlchemy, Pydantic
- UI: Next.js + TypeScript
- Runtime: Docker Compose (Postgres + API + Dashboard)

## Monorepo layout
- `apps/api`: trading backend, domain contracts, risk/execution engines, API routes
- `apps/dashboard`: minimalist control dashboard
- `docs`: blueprint and agent briefs
- `scripts/ops`: bootstrap/deploy/backup/restore scripts for always-on host

## Run locally (containerized, cross-platform)
Works on macOS/Windows/Linux with Docker Desktop.

```bash
docker compose up -d --build
open http://localhost:3000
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
```

## Ops workflow (ROG Ally / Windows Docker host)
- Bootstrap host: `scripts/ops/bootstrap.sh`
- Deploy latest: `scripts/ops/deploy.sh`
- Backup DB: `scripts/ops/backup.sh`
- Restore DB: `scripts/ops/restore.sh <file.sql>`

## Current vertical slice
- Paper broker executes a dummy order intent on startup.
- P&L is persisted in DB and exposed through `/api/overview`.
- Dashboard renders one strategy card and current P&L.
