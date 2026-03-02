from __future__ import annotations

from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session

from ducats.adapters.db.repository import TradingRepository
from ducats.adapters.db.session import get_db, init_db
from ducats.api.schemas import LabItem, OverviewResponse, SettingsResponse, StrategyCard, TradeItem
from ducats.application.services import LabService, TradingService
from ducats.config import settings

app = FastAPI(title="ducats-api", version="0.1.0")


@app.on_event("startup")
def on_startup() -> None:
    init_db()
    from ducats.adapters.db.session import SessionLocal

    db = SessionLocal()
    try:
        repo = TradingRepository(db)
        if repo.latest_overview() is None:
            TradingService(repo).run_smoke_trade()
            LabService(repo).run_once()
    finally:
        db.close()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/overview", response_model=OverviewResponse)
def get_overview(db: Session = Depends(get_db)) -> OverviewResponse:
    overview = TradingRepository(db).latest_overview()
    if overview is None:
        return OverviewResponse(mode=settings.mode, capital=0, pnl=0, drawdown=0, kill_switch=settings.kill_switch)
    return OverviewResponse(
        mode=overview.mode,
        capital=overview.capital,
        pnl=overview.pnl,
        drawdown=overview.drawdown,
        kill_switch=overview.kill_switch,
    )


@app.get("/api/strategies", response_model=list[StrategyCard])
def get_strategies() -> list[StrategyCard]:
    return [
        StrategyCard(
            strategy_id="dummy_momentum_v1",
            objective="Smoke-test paper execution and P&L persistence",
            status="ACTIVE",
            potential_payoff="Configurable directional upside with capped premium risk",
            risk_limits="Max loss/trade, max daily loss, max positions",
        )
    ]


@app.get("/api/trades", response_model=list[TradeItem])
def get_trades(db: Session = Depends(get_db)) -> list[TradeItem]:
    trades = TradingRepository(db).recent_trades(limit=20)
    return [
        TradeItem(
            trade_id=t.trade_id,
            strategy_id=t.strategy_id,
            symbol=t.symbol,
            side=t.side,
            quantity=t.quantity,
            price=t.price,
            pnl=t.pnl,
        )
        for t in trades
    ]


@app.get("/api/lab", response_model=list[LabItem])
def get_lab(db: Session = Depends(get_db)) -> list[LabItem]:
    rows = TradingRepository(db).latest_lab_results(limit=20)
    return [
        LabItem(
            experiment_id=r.experiment_id,
            strategy_id=r.strategy_id,
            sharpe=r.sharpe,
            max_drawdown=r.max_drawdown,
            net_pnl=r.net_pnl,
            promoted=r.promoted,
        )
        for r in rows
    ]


@app.get("/api/settings", response_model=SettingsResponse)
def get_settings() -> SettingsResponse:
    return SettingsResponse(
        mode=settings.mode,
        kill_switch=settings.kill_switch,
        max_loss_per_trade=settings.max_loss_per_trade,
        max_daily_loss=settings.max_daily_loss,
        max_trades_per_day=settings.max_trades_per_day,
        max_open_positions=settings.max_open_positions,
    )
