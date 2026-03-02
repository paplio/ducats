from __future__ import annotations

from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from ducats.adapters.db.models import LabResult, OverviewSnapshot, TradeRecord
from ducats.domain.contracts import BacktestResult, StrategySignal


class TradingRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def save_trade_from_signal(self, signal: StrategySignal, trade_id: str, pnl: float) -> None:
        self.db.add(
            TradeRecord(
                trade_id=trade_id,
                strategy_id=signal.strategy_id,
                symbol=signal.symbol,
                side=signal.side.value,
                quantity=signal.quantity,
                price=signal.limit_price,
                pnl=pnl,
            )
        )
        self.db.commit()

    def trade_exists(self, trade_id: str) -> bool:
        stmt = select(TradeRecord.id).where(TradeRecord.trade_id == trade_id).limit(1)
        row = self.db.execute(stmt).scalar_one_or_none()
        return row is not None

    def save_overview(self, mode: str, capital: float, pnl: float, drawdown: float, kill_switch: bool) -> None:
        self.db.add(
            OverviewSnapshot(
                mode=mode,
                capital=capital,
                pnl=pnl,
                drawdown=drawdown,
                kill_switch=kill_switch,
            )
        )
        self.db.commit()

    def latest_overview(self) -> OverviewSnapshot | None:
        stmt = select(OverviewSnapshot).order_by(desc(OverviewSnapshot.created_at)).limit(1)
        return self.db.execute(stmt).scalar_one_or_none()

    def recent_trades(self, limit: int = 10) -> list[TradeRecord]:
        stmt = select(TradeRecord).order_by(desc(TradeRecord.created_at)).limit(limit)
        return list(self.db.execute(stmt).scalars().all())

    def save_backtest_result(self, result: BacktestResult) -> None:
        self.db.add(
            LabResult(
                experiment_id=result.experiment_id,
                strategy_id=result.strategy_id,
                net_pnl=result.net_pnl,
                sharpe=result.sharpe,
                max_drawdown=result.max_drawdown,
                promoted=result.promoted,
            )
        )
        self.db.commit()

    def latest_lab_results(self, limit: int = 10) -> list[LabResult]:
        stmt = select(LabResult).order_by(desc(LabResult.created_at)).limit(limit)
        return list(self.db.execute(stmt).scalars().all())
