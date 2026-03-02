from __future__ import annotations

from typing import Protocol

from ducats.domain.contracts import Fill, Order, OrderIntent


class BrokerPort(Protocol):
    def place_order(self, intent: OrderIntent) -> Fill:
        ...

    def get_order(self, order_id: str) -> Order | None:
        ...

    def modify_order(self, order_id: str, quantity: int, limit_price: float) -> Order:
        ...

    def cancel_order(self, order_id: str) -> Order:
        ...
