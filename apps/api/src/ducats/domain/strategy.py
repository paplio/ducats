from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any

from ducats.domain.contracts import Fill, OrderSide, StrategySignal, TradeIntent


@dataclass
class MarketSnapshot:
    symbol: str
    ltp: float


@dataclass
class StrategyContext:
    symbol_universe: list[str]
    initial_capital: float
    config: dict[str, Any]


@dataclass(frozen=True)
class StrategyMetadata:
    strategy_id: str
    objective: str
    risk_limits: str


class Strategy(ABC):
    metadata: StrategyMetadata

    @property
    def strategy_id(self) -> str:
        return self.metadata.strategy_id

    @abstractmethod
    def initialize(self, context: StrategyContext) -> None:
        raise NotImplementedError

    @abstractmethod
    def on_market_data(self, snapshot: MarketSnapshot) -> StrategySignal:
        raise NotImplementedError

    @abstractmethod
    def on_fill(self, fill: Fill) -> None:
        raise NotImplementedError


class DummyMomentumStrategy(Strategy):
    metadata = StrategyMetadata(
        strategy_id="dummy_momentum_v1",
        objective="Smoke-test paper execution and persistence",
        risk_limits="Max loss/trade, max daily loss, max positions",
    )

    def __init__(self) -> None:
        self._context: StrategyContext | None = None

    def initialize(self, context: StrategyContext) -> None:
        self._context = context

    def on_market_data(self, snapshot: MarketSnapshot) -> StrategySignal:
        return StrategySignal(
            strategy_id=self.strategy_id,
            trade_intent=TradeIntent.ENTER,
            symbol=snapshot.symbol,
            side=OrderSide.BUY,
            quantity=1,
            limit_price=snapshot.ltp,
            max_loss_inr=500,
            rationale="Smoke-test signal for vertical slice.",
        )

    def on_fill(self, fill: Fill) -> None:
        return


class ThresholdBreakoutStrategy(Strategy):
    metadata = StrategyMetadata(
        strategy_id="threshold_breakout_v1",
        objective="Buy only if price crosses a configured breakout threshold",
        risk_limits="Single-entry filter with explicit max loss per trade",
    )

    def __init__(self, trigger_price: float) -> None:
        self.trigger_price = trigger_price
        self._context: StrategyContext | None = None

    def initialize(self, context: StrategyContext) -> None:
        self._context = context

    def on_market_data(self, snapshot: MarketSnapshot) -> StrategySignal:
        if snapshot.ltp < self.trigger_price:
            return StrategySignal(
                strategy_id=self.strategy_id,
                trade_intent=TradeIntent.NONE,
                symbol=snapshot.symbol,
                side=OrderSide.BUY,
                quantity=0,
                limit_price=snapshot.ltp,
                max_loss_inr=0,
                rationale="Threshold not met; no trade.",
            )
        return StrategySignal(
            strategy_id=self.strategy_id,
            trade_intent=TradeIntent.ENTER,
            symbol=snapshot.symbol,
            side=OrderSide.BUY,
            quantity=1,
            limit_price=snapshot.ltp,
            max_loss_inr=400,
            rationale="Breakout threshold met.",
        )

    def on_fill(self, fill: Fill) -> None:
        return
