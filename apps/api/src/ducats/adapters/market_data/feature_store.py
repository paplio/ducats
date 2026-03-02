from __future__ import annotations

from ducats.domain.market_data import FeatureVector, MarketDataSnapshot


class FeatureBuilder:
    def build(self, snapshot: MarketDataSnapshot, previous_mid: float | None) -> FeatureVector:
        mid = (snapshot.bid + snapshot.ask) / 2
        spread_bps = ((snapshot.ask - snapshot.bid) / mid) * 10000 if mid else 0.0
        if previous_mid is None or previous_mid == 0:
            return_1 = 0.0
        else:
            return_1 = (mid - previous_mid) / previous_mid

        return FeatureVector(
            symbol=snapshot.symbol,
            timestamp=snapshot.timestamp,
            mid_price=round(mid, 4),
            spread_bps=round(spread_bps, 4),
            return_1=round(return_1, 6),
        )
