from __future__ import annotations

from datetime import datetime, timedelta

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from ducats.adapters.db.models import Base
from ducats.adapters.db.repository import TradingRepository
from ducats.application.strategy_lab import StrategyLab
from ducats.domain.market_data import MarketDataSnapshot


def test_strategy_lab_creates_proposal_for_candidate() -> None:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    with Session(engine) as db:
        repo = TradingRepository(db)
        ts = datetime.utcnow()
        for idx, price in enumerate([100.0, 101.0, 102.0, 103.0, 104.0, 105.0]):
            repo.save_market_snapshot(
                MarketDataSnapshot(
                    symbol="NSE:NIFTY",
                    ltp=price,
                    bid=price - 0.1,
                    ask=price + 0.1,
                    oi=1000,
                    volume=500,
                    timestamp=ts + timedelta(minutes=idx),
                )
            )

        result = StrategyLab(repo).run_after_hours_backtest("dummy_momentum_v1")
        assert result.promoted is True
        proposals = repo.latest_promotion_proposals()
        assert len(proposals) == 1
        assert proposals[0].status == "PENDING_REVIEW"
