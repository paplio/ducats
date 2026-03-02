from __future__ import annotations

from datetime import datetime

from ducats.adapters.broker.interfaces import BrokerPort
from ducats.domain.contracts import Fill, Order, OrderIntent, OrderStatus


class PaperBroker(BrokerPort):
    def __init__(self, slippage_bps: float = 5.0, partial_fill_ratio: float = 1.0) -> None:
        self.slippage_bps = slippage_bps
        self.partial_fill_ratio = partial_fill_ratio
        self._orders: dict[str, Order] = {}
        self._order_sequence = 0

    def place_order(self, intent: OrderIntent) -> Fill:
        self._order_sequence += 1
        order_id = f"paper-{self._order_sequence:06d}"
        fill_qty = max(1, int(intent.quantity * self.partial_fill_ratio))
        fill_qty = min(fill_qty, intent.quantity)

        direction = 1.0 if intent.side.value == "BUY" else -1.0
        slipped_price = intent.limit_price * (1 + direction * self.slippage_bps / 10000)
        status = OrderStatus.FILLED if fill_qty == intent.quantity else OrderStatus.PARTIAL

        order = Order(
            order_id=order_id,
            trade_id=intent.trade_id,
            symbol=intent.symbol,
            side=intent.side,
            quantity=intent.quantity,
            filled_quantity=fill_qty,
            avg_price=round(slipped_price, 2),
            status=status,
            created_at=datetime.utcnow(),
        )
        self._orders[order_id] = order
        return Fill(
            order_id=order_id,
            trade_id=intent.trade_id,
            symbol=intent.symbol,
            quantity=fill_qty,
            price=order.avg_price,
            timestamp=datetime.utcnow(),
        )

    def get_order(self, order_id: str) -> Order | None:
        return self._orders.get(order_id)

    def modify_order(self, order_id: str, quantity: int, limit_price: float) -> Order:
        existing = self._orders.get(order_id)
        if existing is None:
            raise ValueError(f"order_not_found:{order_id}")
        updated = existing.model_copy(update={"quantity": quantity, "avg_price": limit_price})
        self._orders[order_id] = updated
        return updated

    def cancel_order(self, order_id: str) -> Order:
        existing = self._orders.get(order_id)
        if existing is None:
            raise ValueError(f"order_not_found:{order_id}")
        cancelled = existing.model_copy(update={"status": OrderStatus.REJECTED})
        self._orders[order_id] = cancelled
        return cancelled
