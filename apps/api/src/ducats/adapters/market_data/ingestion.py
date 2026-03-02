from __future__ import annotations

from ducats.adapters.db.repository import TradingRepository
from ducats.adapters.market_data.feature_store import FeatureBuilder
from ducats.domain.market_data import MarketDataSnapshot


class MarketDataIngestionService:
    def __init__(self, repository: TradingRepository) -> None:
        self.repository = repository
        self.feature_builder = FeatureBuilder()

    def ingest_snapshot(self, snapshot: MarketDataSnapshot) -> None:
        previous = self.repository.latest_market_snapshot(snapshot.symbol)
        previous_mid = None
        if previous is not None:
            previous_mid = (previous.bid + previous.ask) / 2

        self.repository.save_market_snapshot(snapshot)
        feature = self.feature_builder.build(snapshot, previous_mid=previous_mid)
        self.repository.save_feature_vector(feature)
