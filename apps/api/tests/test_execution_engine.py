from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from ducats.adapters.broker.paper import PaperBroker
from ducats.adapters.db.models import Base
from ducats.adapters.db.repository import TradingRepository
from ducats.application.execution_engine import ExecutionEngine
from ducats.domain.contracts import OrderSide, StrategySignal, TradeIntent


def test_execution_engine_persists_trade() -> None:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    with Session(engine) as db:
        repo = TradingRepository(db)
        signal = StrategySignal(
            strategy_id="s1",
            trade_intent=TradeIntent.ENTER,
            symbol="NSE:NIFTY",
            side=OrderSide.BUY,
            quantity=1,
            limit_price=100.0,
            max_loss_inr=100,
            rationale="test",
        )
        pnl = ExecutionEngine(PaperBroker(), repo).execute_signal(signal, trade_id="t1")
        assert isinstance(pnl, float)
        trades = repo.recent_trades()
        assert len(trades) == 1
        assert trades[0].trade_id == "t1"
        persisted_order = repo.get_order("paper-000001")
        assert persisted_order is not None


def test_execution_engine_idempotent_trade_id() -> None:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    with Session(engine) as db:
        repo = TradingRepository(db)
        signal = StrategySignal(
            strategy_id="s1",
            trade_intent=TradeIntent.ENTER,
            symbol="NSE:NIFTY",
            side=OrderSide.BUY,
            quantity=1,
            limit_price=100.0,
            max_loss_inr=100,
            rationale="test",
        )
        executor = ExecutionEngine(PaperBroker(), repo)
        _ = executor.execute_signal(signal, trade_id="t1")
        second = executor.execute_signal(signal, trade_id="t1")
        assert second == 0.0
        assert len(repo.recent_trades()) == 1
