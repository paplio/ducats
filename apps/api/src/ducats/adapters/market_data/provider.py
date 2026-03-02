from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass

from ducats.domain.market_data import MarketDataSnapshot
from ducats.domain.strategy import MarketSnapshot


@dataclass
class Tick:
    symbol: str
    ltp: float
    bid: float
    ask: float
    oi: int
    volume: int


class MarketDataProvider:
    def get_snapshot(self, symbol: str) -> MarketSnapshot:
        raise NotImplementedError

    def stream_ticks(self, symbols: list[str]) -> Iterator[Tick]:
        raise NotImplementedError

    def get_quote_snapshot(self, symbol: str) -> MarketDataSnapshot:
        raise NotImplementedError


class StaticMarketDataProvider(MarketDataProvider):
    def __init__(self, price_map: dict[str, float]) -> None:
        self.price_map = price_map

    def get_snapshot(self, symbol: str) -> MarketSnapshot:
        return MarketSnapshot(symbol=symbol, ltp=self.price_map[symbol])

    def stream_ticks(self, symbols: list[str]) -> Iterator[Tick]:
        for symbol in symbols:
            ltp = self.price_map[symbol]
            yield Tick(symbol=symbol, ltp=ltp, bid=ltp - 1.0, ask=ltp + 1.0, oi=1000, volume=500)

    def get_quote_snapshot(self, symbol: str) -> MarketDataSnapshot:
        from datetime import datetime

        ltp = self.price_map[symbol]
        return MarketDataSnapshot(
            symbol=symbol,
            ltp=ltp,
            bid=ltp - 1.0,
            ask=ltp + 1.0,
            oi=1000,
            volume=500,
            timestamp=datetime.utcnow(),
        )
