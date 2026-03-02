from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from ducats.adapters.db.models import Base
from ducats.adapters.db.repository import TradingRepository
from ducats.application.strategy_lab import StrategyLab


def test_strategy_lab_persists_result() -> None:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    with Session(engine) as db:
        repo = TradingRepository(db)
        result = StrategyLab(repo).run_after_hours_backtest("dummy")
        assert result.strategy_id == "dummy"
        assert len(repo.latest_lab_results()) == 1
