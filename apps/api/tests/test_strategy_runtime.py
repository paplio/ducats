from __future__ import annotations

from ducats.application.strategy_registry import build_default_registry
from ducats.application.strategy_runtime import StrategyRuntime
from ducats.domain.contracts import TradeIntent
from ducats.domain.strategy import MarketSnapshot, StrategyContext


def test_strategy_runtime_switches_active_strategy() -> None:
    runtime = StrategyRuntime(
        registry=build_default_registry(),
        active_strategy_id="dummy_momentum_v1",
        context=StrategyContext(symbol_universe=["NSE:NIFTY"], initial_capital=20000, config={}),
    )

    first = runtime.on_market_data(MarketSnapshot(symbol="NSE:NIFTY", ltp=22500.0))
    assert first.strategy_id == "dummy_momentum_v1"
    assert first.trade_intent == TradeIntent.ENTER

    runtime.set_active_strategy("threshold_breakout_v1")
    second = runtime.on_market_data(MarketSnapshot(symbol="NSE:NIFTY", ltp=22000.0))
    assert second.strategy_id == "threshold_breakout_v1"
    assert second.trade_intent == TradeIntent.NONE
