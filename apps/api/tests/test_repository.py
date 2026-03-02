from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from ducats.adapters.db.models import Base
from ducats.adapters.db.repository import TradingRepository
from datetime import datetime

from ducats.domain.contracts import BacktestResult, Order, OrderSide, OrderStatus
from ducats.domain.market_data import InstrumentDefinition


def test_repository_saves_and_reads_overview_and_lab() -> None:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    with Session(engine) as db:
        repo = TradingRepository(db)
        repo.save_overview(mode="paper", capital=10000, pnl=10, drawdown=-5, kill_switch=False)
        latest = repo.latest_overview()
        assert latest is not None
        assert latest.capital == 10000

        repo.save_backtest_result(
            BacktestResult(
                experiment_id="exp1",
                strategy_id="s1",
                sharpe=1.1,
                max_drawdown=-10,
                net_pnl=500,
                promoted=False,
            )
        )
        assert len(repo.latest_lab_results()) == 1

        repo.save_instruments(
            [
                InstrumentDefinition(
                    exchange="NSE",
                    tradingsymbol="NSE:NIFTY",
                    instrument_token=256265,
                    lot_size=65,
                    tick_size=0.05,
                    instrument_type="INDEX",
                )
            ]
        )
        assert len(repo.list_instruments()) == 1

        repo.save_order(
            Order(
                order_id="o1",
                trade_id="t1",
                symbol="NSE:NIFTY",
                side=OrderSide.BUY,
                quantity=1,
                filled_quantity=0,
                avg_price=100,
                status=OrderStatus.PENDING,
                created_at=datetime.utcnow(),
            )
        )
        assert repo.get_order("o1") is not None
        assert len(repo.list_open_orders()) == 1
