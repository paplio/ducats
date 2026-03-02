from __future__ import annotations

from typing import Any

from ducats.adapters.broker.live import LiveBroker
from ducats.domain.contracts import OrderIntent, OrderSide, OrderStatus, OrderType


class FakeGateway:
    def __init__(self) -> None:
        self.orders: dict[str, dict[str, Any]] = {}
        self.counter = 0

    def place_regular_order(self, payload: dict[str, Any]) -> dict[str, Any]:
        self.counter += 1
        order_id = f"live-{self.counter}"
        self.orders[order_id] = {
            "order_id": order_id,
            "tag": payload["tag"],
            "tradingsymbol": payload["tradingsymbol"],
            "transaction_type": payload["transaction_type"],
            "quantity": payload["quantity"],
            "filled_quantity": payload["quantity"],
            "average_price": payload["price"],
            "status": "COMPLETE",
        }
        return {"order_id": order_id}

    def get_order(self, order_id: str) -> dict[str, Any] | None:
        return self.orders.get(order_id)

    def modify_order(self, order_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        order = self.orders[order_id]
        order["quantity"] = payload["quantity"]
        order["average_price"] = payload["price"]
        order["status"] = "OPEN"
        return {"order_id": order_id}

    def cancel_order(self, order_id: str) -> dict[str, Any]:
        self.orders[order_id]["status"] = "CANCELLED"
        return {"order_id": order_id}


def test_live_broker_places_and_maps_orders() -> None:
    broker = LiveBroker(FakeGateway())
    fill = broker.place_order(
        OrderIntent(
            trade_id="trade-1",
            symbol="NIFTY26MARFUT",
            side=OrderSide.BUY,
            quantity=1,
            order_type=OrderType.LIMIT,
            limit_price=22500,
        )
    )
    assert fill.quantity == 1
    fetched = broker.get_order(fill.order_id)
    assert fetched is not None
    assert fetched.status == OrderStatus.FILLED


def test_live_broker_modify_and_cancel() -> None:
    broker = LiveBroker(FakeGateway())
    fill = broker.place_order(
        OrderIntent(
            trade_id="trade-1",
            symbol="NIFTY26MARFUT",
            side=OrderSide.SELL,
            quantity=2,
            order_type=OrderType.LIMIT,
            limit_price=22600,
        )
    )
    modified = broker.modify_order(fill.order_id, quantity=1, limit_price=22550)
    assert modified.quantity == 1
    assert modified.status == OrderStatus.PENDING

    cancelled = broker.cancel_order(fill.order_id)
    assert cancelled.status == OrderStatus.REJECTED
