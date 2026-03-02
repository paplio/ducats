from __future__ import annotations

from ducats.domain.strategy import Strategy


class StrategyRuntime:
    def __init__(self, strategy: Strategy) -> None:
        self.strategy = strategy
        self.strategy.initialize()
