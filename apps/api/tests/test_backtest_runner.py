from __future__ import annotations

from datetime import datetime, timedelta

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from ducats.adapters.db.models import Base
from ducats.adapters.db.repository import TradingRepository
from ducats.application.backtest_runner import BacktestReplayRunner
from ducats.domain.contracts import ReplayBacktestConfig
from ducats.domain.market_data import MarketDataSnapshot


def test_backtest_replay_runner_generates_metrics() -> None:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    with Session(engine) as db:
        repo = TradingRepository(db)
        ts = datetime.utcnow()
        for idx, price in enumerate([100.0, 101.0, 102.0, 101.5, 103.0]):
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

        result = BacktestReplayRunner(repo).run(
            ReplayBacktestConfig(strategy_id="dummy_momentum_v1", symbol="NSE:NIFTY", max_signals=3)
        )
        assert result.total_signals > 0
        assert result.status == "COMPLETED"


def test_backtest_replay_runner_handles_insufficient_data() -> None:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    with Session(engine) as db:
        repo = TradingRepository(db)
        result = BacktestReplayRunner(repo).run(
            ReplayBacktestConfig(strategy_id="dummy_momentum_v1", symbol="NSE:NIFTY")
        )
        assert result.total_signals == 0
        assert result.net_pnl == 0.0
