from __future__ import annotations

from datetime import datetime

from ducats.adapters.market_data.feature_store import FeatureBuilder
from ducats.domain.market_data import MarketDataSnapshot


def test_feature_builder_generates_spread_and_return() -> None:
    snapshot = MarketDataSnapshot(
        symbol="NSE:NIFTY",
        ltp=22500,
        bid=22499,
        ask=22501,
        oi=100,
        volume=200,
        timestamp=datetime.utcnow(),
    )
    feature = FeatureBuilder().build(snapshot=snapshot, previous_mid=22400)
    assert feature.mid_price == 22500
    assert feature.spread_bps > 0
    assert feature.return_1 > 0
