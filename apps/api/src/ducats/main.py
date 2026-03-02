from __future__ import annotations

from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session

from ducats.adapters.db.repository import TradingRepository
from ducats.adapters.db.session import get_db, init_db
from ducats.api.schemas import (
    FeatureItem,
    InstrumentItem,
    LabItem,
    OrderItem,
    OverviewResponse,
    PromotionProposalItem,
    SettingsResponse,
    StrategyCard,
    TradeItem,
)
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
def get_strategies(db: Session = Depends(get_db)) -> list[StrategyCard]:
    strategies = TradingService(TradingRepository(db)).list_strategies()
    return [StrategyCard(**item) for item in strategies]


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


@app.get("/api/orders", response_model=list[OrderItem])
def get_orders(db: Session = Depends(get_db)) -> list[OrderItem]:
    rows = TradingRepository(db).recent_orders(limit=20)
    return [
        OrderItem(
            order_id=row.order_id,
            trade_id=row.trade_id,
            symbol=row.symbol,
            side=row.side,
            quantity=row.quantity,
            filled_quantity=row.filled_quantity,
            avg_price=row.avg_price,
            status=row.status,
        )
        for row in rows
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
            total_signals=r.total_signals,
            win_rate=r.win_rate,
            status=r.status,
            requires_approval=r.requires_approval,
            notes=r.notes,
            promoted=r.promoted,
        )
        for r in rows
    ]


@app.get("/api/lab/proposals", response_model=list[PromotionProposalItem])
def get_lab_proposals(db: Session = Depends(get_db)) -> list[PromotionProposalItem]:
    rows = TradingRepository(db).latest_promotion_proposals(limit=20)
    return [
        PromotionProposalItem(
            proposal_id=row.proposal_id,
            experiment_id=row.experiment_id,
            strategy_id=row.strategy_id,
            summary=row.summary,
            risks=row.risks,
            recommended_constraints=row.recommended_constraints,
            requires_human_approval=row.requires_human_approval,
            status=row.status,
        )
        for row in rows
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


@app.get("/api/market/instruments", response_model=list[InstrumentItem])
def get_instruments(db: Session = Depends(get_db)) -> list[InstrumentItem]:
    rows = TradingRepository(db).list_instruments(limit=100)
    return [
        InstrumentItem(
            exchange=row.exchange,
            tradingsymbol=row.tradingsymbol,
            instrument_token=row.instrument_token,
            lot_size=row.lot_size,
            tick_size=row.tick_size,
            expiry=row.expiry,
            strike=row.strike,
            instrument_type=row.instrument_type,
        )
        for row in rows
    ]


@app.get("/api/market/features/latest", response_model=FeatureItem | None)
def get_latest_feature(symbol: str = "NSE:NIFTY", db: Session = Depends(get_db)) -> FeatureItem | None:
    row = TradingRepository(db).latest_feature_vector(symbol)
    if row is None:
        return None
    return FeatureItem(
        symbol=row.symbol,
        mid_price=row.mid_price,
        spread_bps=row.spread_bps,
        return_1=row.return_1,
    )
