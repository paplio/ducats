from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass

from ducats.domain.strategy import MarketSnapshot


@dataclass
class Tick:
    symbol: str
    ltp: float


class MarketDataProvider:
    def get_snapshot(self, symbol: str) -> MarketSnapshot:
        raise NotImplementedError

    def stream_ticks(self, symbols: list[str]) -> Iterator[Tick]:
        raise NotImplementedError


class StaticMarketDataProvider(MarketDataProvider):
    def __init__(self, price_map: dict[str, float]) -> None:
        self.price_map = price_map

    def get_snapshot(self, symbol: str) -> MarketSnapshot:
        return MarketSnapshot(symbol=symbol, ltp=self.price_map[symbol])

    def stream_ticks(self, symbols: list[str]) -> Iterator[Tick]:
        for symbol in symbols:
            yield Tick(symbol=symbol, ltp=self.price_map[symbol])
