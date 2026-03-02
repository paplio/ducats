from __future__ import annotations

from ducats.domain.strategy import DummyMomentumStrategy, Strategy, ThresholdBreakoutStrategy


class StrategyRegistry:
    def __init__(self) -> None:
        self._strategies: dict[str, Strategy] = {}

    def register(self, strategy: Strategy) -> None:
        if strategy.strategy_id in self._strategies:
            raise ValueError(f"duplicate_strategy:{strategy.strategy_id}")
        self._strategies[strategy.strategy_id] = strategy

    def get(self, strategy_id: str) -> Strategy:
        strategy = self._strategies.get(strategy_id)
        if strategy is None:
            raise KeyError(f"strategy_not_found:{strategy_id}")
        return strategy

    def list(self) -> list[Strategy]:
        return list(self._strategies.values())


def build_default_registry() -> StrategyRegistry:
    registry = StrategyRegistry()
    registry.register(DummyMomentumStrategy())
    registry.register(ThresholdBreakoutStrategy(trigger_price=22490.0))
    return registry
