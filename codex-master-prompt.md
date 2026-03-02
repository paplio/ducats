# Codex Master Prompt for Modular Automated Options Trading System With Paper Trading and UI

## System context and goals

You will be building a **modular** automated trading + research system for Indian index options that can run in two modes: **paper trading** and **live trading** (broker adapter). The system must support a “strategy lab / simulation module” that runs during non-market hours to backtest, evaluate, and propose strategy updates for later deployment.

Development environment: **MacBook Air (local dev)**.  
Runtime environment: **Docked ROG Ally (always-on home server, local network)**. Design for **local-first**, low-maintenance operation with containerized services. Provide a workflow where code is authored on the Mac, pushed to a repo, and pulled/runs on the ROG Ally via Docker Compose.

Key non-functional goals:
- Strong modularity and clear interfaces so we can add **new ML approaches** later without touching order execution code.
- Safety: paper trading must never place real orders; live trading must be gated by deterministic risk checks and a kill switch.
- A minimalist, modern dashboard UI **inspired by Zerodha’s simplicity**: strategies overview, P&L, capital, positions, signals, and plain-language strategy summaries (and projected payoff/risk for the current trade idea).

Compliance note: design with future-proofed audit trails and strict risk controls aligned with Indian retail algo expectations from exchanges/regulators such as entity["organization","Securities and Exchange Board of India","market regulator india"] and entity["organization","National Stock Exchange of India","stock exchange india"].

## How to split work across Codex agents

Use multiple Codex agents (or multiple iterations) with clear ownership boundaries. Each agent must:
- Implement code + unit tests + minimal docs for their module.
- Respect shared contracts (types/schemas) and **must not couple** to internal details of other modules.
- Expose a clean API surface (Python package interface + REST endpoints where required).
- Provide an example config and a “smoke test” script.

Recommended breakdown:
- Agent A: Repo scaffold, shared contracts, dev tooling, Docker Compose, CI-style checks.
- Agent B: Broker interfaces + live adapter skeleton + paper broker engine.
- Agent C: Market data ingestion + storage + instrument master + feature store.
- Agent D: Strategy engine plugin system + strategy library skeleton + ML model interfaces.
- Agent E: Risk engine + execution/OMS + state machine + reconciliation.
- Agent F: Backtesting/simulation lab + experiment registry + promotion workflow.
- Agent G: UI dashboard (minimalist) + backend API aggregator endpoints.
- Agent H: Deployment on ROG Ally + operations scripts (start/stop, backups, logs, alerts).

## Codex master prompt to copy/paste

```text
You are Codex. Build a modular, production-minded automated index options trading + research system for India, designed to be developed on a MacBook Air and run 24/7 on a docked ROG Ally home server on the same local network.

Your output must be split into multiple “Agent Task Briefs” PLUS an initial repo scaffold implementation plan. I will run these tasks sequentially with separate agents, so you must define clear boundaries and stable interfaces.

HARD REQUIREMENTS
- Modularity: isolate modules so we can add new ML approaches later without rewriting execution/risk/broker code.
- Dual-mode trading:
  1) PAPER TRADING mode: simulate orders and track P&L without placing real orders.
  2) LIVE TRADING mode: broker adapter that can place/modify/cancel orders.
- SAME interfaces for PaperBroker and LiveBroker (dependency inversion).
- Safety: live execution must pass deterministic validations and risk gates; include kill switch.
- Observability: structured logs, event/audit log, health checks, and alerts.
- Minimalist modern UI dashboard inspired by Zerodha:
  - Tracks strategies, P&L, current capital, open positions, open orders
  - Strategy cards with: objective, entry/exit logic summary, current status, potential payoff summary, risk limits
  - Shows: last N signals, last N trades, drawdown, daily loss limit status, system health
- Strategy Lab / Simulation module:
  - Runs after market hours
  - Can run backtests/simulations, evaluate strategies, store results, and propose “promotion candidates”
  - Must NOT auto-deploy to live; it should generate a human-reviewable proposal and require manual approval.

ASSUME
- Language: Python 3.11+ for backend; TypeScript + React/Next.js for dashboard.
- Use Docker Compose for local + ROG Ally deployment.
- Prefer lightweight but robust storage: Postgres (for trades/positions/experiments) + optional TimescaleDB OR SQLite if you can justify simplicity; if Postgres, define migration tooling.
- Provide a local REST API for the dashboard and internal services (FastAPI preferred).
- Use Pydantic models and strict typing; include mypy/ruff or similar linting.

DO NOT
- Do not hardcode instruments; contract resolution should use an instrument master loader.
- Do not allow the LLM (if integrated later) to place orders directly. Any model output must be validated via schema and deterministic gates.
- Do not build a monolith. Use modular packages and/or services with explicit contracts.

DELIVERABLES
1) A repo blueprint:
   - Directory structure
   - Service boundaries
   - Shared “contracts” package with all core data models (OrderIntent, Order, Fill, Position, StrategySignal, RiskCheck, BacktestResult, etc.)
   - Local dev scripts (Makefile or task runner)
   - Docker Compose file(s)
2) Agent Task Briefs: Create 8 briefs (A–H):
   - Purpose and scope
   - Owned files/directories
   - Public interfaces (Python classes, REST endpoints, events)
   - Test requirements and acceptance criteria
   - “Definition of done”
3) Implement the initial scaffold:
   - Create the monorepo structure with placeholder packages/services and working CI-like checks locally.
   - Include a small “hello world” vertical slice:
     - PaperBroker executes a dummy order intent
     - P&L updates are written to DB
     - Dashboard shows a single strategy card and a P&L number

ARCHITECTURE CONSTRAINTS
- Use a clean architecture / hexagonal pattern:
  - Domain: pure logic, no I/O
  - Adapters: broker, database, market data, UI API
  - Application: orchestration, workflows, state machines
- Create a Strategy interface:
  - initialize(context)
  - on_market_data(snapshot)-> StrategySignal (structured)
  - on_fill(fill)-> updated signal/state
- Create a RiskEngine:
  - validate_signal(signal, account_state)-> RiskDecision
  - enforce limits: max loss/trade, max daily loss, max trades/day, max open positions, max premium at risk
- Create an ExecutionEngine:
  - converts StrategySignal-> OrderIntent(s)
  - idempotent execution with trade_id
  - reconciliation loop that can recover from restart
- Create a MarketData service (pluggable providers):
  - Provider interface: get_snapshot(), stream_ticks()
  - Persist ticks/snapshots for backtesting later

PAPER TRADING ENGINE REQUIREMENTS
- Simulated fill model:
  - baseline: fill at mid (or configurable bid/ask) with configurable slippage bps
  - support partial fills and order state transitions
- Mark-to-market accounting:
  - maintains positions and P&L (realized/unrealized)
  - daily reset logic (configurable)
- Uses the same Order types and validations as live mode.

STRATEGY LAB REQUIREMENTS
- Backtest runner:
  - consumes stored snapshots/ticks/candles
  - can replay a strategy (same code as live) to avoid simulation drift
- Experiment registry:
  - stores config, metrics, artifacts
  - produces a “promotion proposal” format:
    - what changed, why, metrics, risks, recommended constraints
- A scheduler that runs the lab after hours

UI DASHBOARD REQUIREMENTS
- Minimalist modern design:
  - clean layout, whitespace, subtle typography
  - light theme default, optional dark theme
- Pages:
  - Overview: capital, P&L, drawdown, live/paper mode indicator, system health
  - Strategies: list + detail view per strategy (rules summary, parameters, last signals, performance)
  - Trades: fills, orders, P&L per trade, filters
  - Lab: latest backtests, best candidates, promotion proposals
  - Settings: risk limits, mode toggle (paper/live), allowed strategies, kill switch
- Backend API endpoints for UI:
  - /api/overview
  - /api/strategies
  - /api/trades
  - /api/lab
  - /api/settings

ROG ALLY DEPLOYMENT
- Provide scripts:
  - bootstrap (install Docker, prepare volumes)
  - deploy (pull latest, migrate DB, restart services)
  - backup/restore (DB + configs)
- Provide local network access:
  - dashboard accessible from MacBook Air via http://rog-ally.local:PORT (mDNS if possible)
- Ensure services auto-restart on reboot.

SECURITY
- Secrets should never be committed.
- Use .env + optional OS keychain integration; document where secrets live.
- Provide audit logs and role separation (paper vs live).
- Include kill switch: one file/env setting or API flag that stops new orders immediately.

OUTPUT FORMAT
- First: repo blueprint + architecture explanation (concise).
- Second: Agent Task Briefs A–H.
- Third: initial scaffold code (file tree + key files) with instructions to run locally on Mac and on ROG Ally via Docker Compose.
- Include tests and a minimal working dashboard.

Start now.
```

## Notes on developing on MacBook Air and running on a docked ROG Ally

- Prefer **containerized services** (Docker Compose) so Mac ↔ ROG differences don’t matter. Keep CPU/memory usage low; schedule heavy backtests overnight with configurable limits.
- Make the runtime “pull-only”: the ROG Ally should pull from your repo and run `docker compose up -d` (or a small deploy script). If you use a hosted repo like entity["company","GitHub","code hosting platform"], keep secrets on the ROG Ally only.
- Ensure the dashboard and API bind to the LAN interface and are protected (at least by LAN-only access; optionally basic auth).

## Inputs you should provide to Codex later

When you’re ready to implement broker live mode, you’ll supply:
- Broker API credentials (kept out of git), postback URL, and allowed order types.
- Explicit risk policy: max premium at risk, max daily loss, max open positions, allowed strategies, allowed trading hours, whether overnight positions are allowed.
- Whether the live adapter should be enabled at all initially (recommended: paper-only until lab and monitoring are solid).