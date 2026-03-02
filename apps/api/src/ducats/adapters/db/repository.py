from __future__ import annotations

from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from ducats.adapters.db.models import (
    FeatureVectorRecord,
    InstrumentRecord,
    LabResult,
    MarketSnapshotRecord,
    OverviewSnapshot,
    TradeRecord,
)
from ducats.domain.contracts import BacktestResult, StrategySignal
from ducats.domain.market_data import FeatureVector, InstrumentDefinition, MarketDataSnapshot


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

    def save_instruments(self, instruments: list[InstrumentDefinition]) -> None:
        for instrument in instruments:
            existing = self.db.execute(
                select(InstrumentRecord).where(InstrumentRecord.tradingsymbol == instrument.tradingsymbol).limit(1)
            ).scalar_one_or_none()
            if existing is None:
                self.db.add(
                    InstrumentRecord(
                        exchange=instrument.exchange,
                        tradingsymbol=instrument.tradingsymbol,
                        instrument_token=instrument.instrument_token,
                        lot_size=instrument.lot_size,
                        tick_size=instrument.tick_size,
                        expiry=instrument.expiry,
                        strike=instrument.strike,
                        instrument_type=instrument.instrument_type,
                    )
                )
                continue
            existing.exchange = instrument.exchange
            existing.instrument_token = instrument.instrument_token
            existing.lot_size = instrument.lot_size
            existing.tick_size = instrument.tick_size
            existing.expiry = instrument.expiry
            existing.strike = instrument.strike
            existing.instrument_type = instrument.instrument_type
        self.db.commit()

    def list_instruments(self, limit: int = 200) -> list[InstrumentRecord]:
        stmt = select(InstrumentRecord).order_by(desc(InstrumentRecord.created_at)).limit(limit)
        return list(self.db.execute(stmt).scalars().all())

    def save_market_snapshot(self, snapshot: MarketDataSnapshot) -> None:
        self.db.add(
            MarketSnapshotRecord(
                symbol=snapshot.symbol,
                ltp=snapshot.ltp,
                bid=snapshot.bid,
                ask=snapshot.ask,
                oi=snapshot.oi,
                volume=snapshot.volume,
                timestamp=snapshot.timestamp,
            )
        )
        self.db.commit()

    def latest_market_snapshot(self, symbol: str) -> MarketSnapshotRecord | None:
        stmt = (
            select(MarketSnapshotRecord)
            .where(MarketSnapshotRecord.symbol == symbol)
            .order_by(desc(MarketSnapshotRecord.timestamp))
            .limit(1)
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def save_feature_vector(self, feature: FeatureVector) -> None:
        self.db.add(
            FeatureVectorRecord(
                symbol=feature.symbol,
                timestamp=feature.timestamp,
                mid_price=feature.mid_price,
                spread_bps=feature.spread_bps,
                return_1=feature.return_1,
            )
        )
        self.db.commit()

    def latest_feature_vector(self, symbol: str) -> FeatureVectorRecord | None:
        stmt = (
            select(FeatureVectorRecord)
            .where(FeatureVectorRecord.symbol == symbol)
            .order_by(desc(FeatureVectorRecord.timestamp))
            .limit(1)
        )
        return self.db.execute(stmt).scalar_one_or_none()
