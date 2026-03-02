from __future__ import annotations

from datetime import datetime

from ducats.adapters.broker.interfaces import BrokerPort
from ducats.domain.contracts import Fill, OrderIntent


class PaperBroker(BrokerPort):
    def __init__(self, slippage_bps: float = 5.0, partial_fill_ratio: float = 1.0) -> None:
        self.slippage_bps = slippage_bps
        self.partial_fill_ratio = partial_fill_ratio

    def place_order(self, intent: OrderIntent) -> Fill:
        slipped_price = intent.limit_price * (1 + self.slippage_bps / 10000)
        fill_qty = max(1, int(intent.quantity * self.partial_fill_ratio))
        return Fill(
            order_id=f"paper-{intent.trade_id}",
            trade_id=intent.trade_id,
            symbol=intent.symbol,
            quantity=fill_qty,
            price=round(slipped_price, 2),
            timestamp=datetime.utcnow(),
        )
