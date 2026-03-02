# Agent Task Briefs

## A. Scaffold and Tooling
- Purpose: monorepo baseline, contracts package, CI checks, compose.
- Owns: root tooling, `apps/api` scaffold, `docker-compose.yml`, `Makefile`.
- Public interfaces: shared contracts module import path.
- Tests: lint + mypy + pytest smoke.
- Done: `docker compose up` launches db/api/dashboard.

## B. Broker Interfaces
- Purpose: dependency-inverted broker port and adapters.
- Owns: `adapters/broker`.
- Public interfaces: `BrokerPort`, `PaperBroker`, `LiveBroker` skeleton.
- Tests: order-state transitions and partial fill simulation.
- Done: paper broker passes contract tests.

## C. Market Data
- Purpose: pluggable market data providers and persistence.
- Owns: `adapters/market_data`.
- Public interfaces: `MarketDataProvider.get_snapshot/stream_ticks`.
- Tests: provider mocks and persistence serialization.
- Done: snapshots persisted and retrievable for replay.

## D. Strategy Engine
- Purpose: plugin system and strategy base.
- Owns: `domain/strategy.py`, `application/strategy_runtime.py`.
- Public interfaces: strategy lifecycle methods.
- Tests: signal generation contract tests.
- Done: one dummy strategy and registry wiring.

## E. Risk + Execution
- Purpose: deterministic gates, idempotent execution, reconciliation.
- Owns: `application/risk_engine.py`, `application/execution_engine.py`.
- Public interfaces: `validate_signal`, `execute_signal`.
- Tests: kill-switch, daily loss, max trades/day.
- Done: execution blocked on policy breaches.

## F. Strategy Lab
- Purpose: backtest runner, experiment registry, promotion proposal.
- Owns: `application/strategy_lab.py`, experiment tables.
- Public interfaces: proposal payload and listing endpoint.
- Tests: replay consistency and registry persistence.
- Done: after-hours lab run creates proposal row.

## G. Dashboard
- Purpose: minimalist UI pages for overview/strategies/trades/lab/settings.
- Owns: `apps/dashboard`.
- Public interfaces: consumes `/api/*` endpoints.
- Tests: component render tests for core cards.
- Done: overview shows mode, P&L, strategy card.

## H. ROG Ally Operations
- Purpose: deployment, backups, restore, uptime workflows.
- Owns: `scripts/ops` and ops docs.
- Public interfaces: shell scripts `bootstrap/deploy/backup/restore`.
- Tests: script shellcheck and dry-run execution.
- Done: pull+restart+healthcheck complete on host.
