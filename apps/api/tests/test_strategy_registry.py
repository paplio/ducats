from __future__ import annotations

import pytest

from ducats.application.strategy_registry import StrategyRegistry
from ducats.domain.strategy import DummyMomentumStrategy


def test_strategy_registry_register_and_get() -> None:
    registry = StrategyRegistry()
    strategy = DummyMomentumStrategy()
    registry.register(strategy)
    assert registry.get(strategy.strategy_id) is strategy


def test_strategy_registry_rejects_duplicates() -> None:
    registry = StrategyRegistry()
    registry.register(DummyMomentumStrategy())
    with pytest.raises(ValueError):
        registry.register(DummyMomentumStrategy())
