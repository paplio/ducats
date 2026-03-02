from __future__ import annotations

from ducats.application.strategy_registry import StrategyRegistry
from ducats.domain.contracts import Fill, StrategySignal
from ducats.domain.strategy import MarketSnapshot, StrategyContext


class StrategyRuntime:
    def __init__(
        self,
        registry: StrategyRegistry,
        active_strategy_id: str,
        context: StrategyContext,
    ) -> None:
        self.registry = registry
        self.context = context
        self.active_strategy_id = active_strategy_id
        for strategy in self.registry.list():
            strategy.initialize(context)

    def set_active_strategy(self, strategy_id: str) -> None:
        _ = self.registry.get(strategy_id)
        self.active_strategy_id = strategy_id

    def on_market_data(self, snapshot: MarketSnapshot) -> StrategySignal:
        strategy = self.registry.get(self.active_strategy_id)
        return strategy.on_market_data(snapshot)

    def on_fill(self, fill: Fill) -> None:
        strategy = self.registry.get(self.active_strategy_id)
        strategy.on_fill(fill)
