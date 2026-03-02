from __future__ import annotations

from datetime import datetime

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from ducats.adapters.db.models import Base
from ducats.adapters.db.repository import TradingRepository
from ducats.adapters.market_data.ingestion import MarketDataIngestionService
from ducats.domain.market_data import MarketDataSnapshot


def test_ingestion_persists_snapshot_and_feature() -> None:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    with Session(engine) as db:
        repo = TradingRepository(db)
        service = MarketDataIngestionService(repo)

        service.ingest_snapshot(
            MarketDataSnapshot(
                symbol="NSE:NIFTY",
                ltp=22500,
                bid=22499,
                ask=22501,
                oi=100,
                volume=200,
                timestamp=datetime.utcnow(),
            )
        )

        latest_snapshot = repo.latest_market_snapshot("NSE:NIFTY")
        latest_feature = repo.latest_feature_vector("NSE:NIFTY")

        assert latest_snapshot is not None
        assert latest_feature is not None
        assert latest_feature.symbol == "NSE:NIFTY"
