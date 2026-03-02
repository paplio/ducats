# Repo Blueprint

## Service boundaries
- `apps/api`: FastAPI backend with clean architecture layers (domain, application, adapters, API).
- `apps/dashboard`: Next.js UI consuming API aggregator endpoints.
- `docs`: architecture notes and agent task briefs.
- `scripts/ops`: bootstrap/deploy/backup/restore scripts for ROG Ally host.

## Storage
- Postgres in Docker Compose for positions/trades/experiments/settings.
- SQLAlchemy models with startup table creation for scaffold.

## Contracts
- Pydantic models in `apps/api/src/ducats/domain/contracts.py`:
  - `OrderIntent`, `Order`, `Fill`, `Position`, `StrategySignal`, `RiskDecision`, `BacktestResult`.

## Vertical slice
- Dummy strategy emits a paper-trade signal.
- Execution engine validates through RiskEngine.
- PaperBroker simulates a fill and writes order/fill/pnl rows.
- API exposes `/api/overview` and `/api/strategies` for dashboard cards.
