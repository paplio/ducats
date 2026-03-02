from __future__ import annotations

from dataclasses import dataclass

from ducats.domain.contracts import Fill, OrderSide, StrategySignal, TradeIntent


@dataclass
class MarketSnapshot:
    symbol: str
    ltp: float


class Strategy:
    strategy_id: str

    def initialize(self) -> None:
        return

    def on_market_data(self, snapshot: MarketSnapshot) -> StrategySignal:
        raise NotImplementedError

    def on_fill(self, fill: Fill) -> None:
        return


class DummyMomentumStrategy(Strategy):
    strategy_id = "dummy_momentum_v1"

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
