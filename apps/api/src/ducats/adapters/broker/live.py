from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime
from typing import Any, Protocol

from ducats.adapters.broker.interfaces import BrokerPort
from ducats.domain.contracts import Fill, Order, OrderIntent, OrderSide, OrderStatus


class LiveOrderGateway(Protocol):
    def place_regular_order(self, payload: Mapping[str, Any]) -> Mapping[str, Any]:
        ...

    def get_order(self, order_id: str) -> Mapping[str, Any] | None:
        ...

    def modify_order(self, order_id: str, payload: Mapping[str, Any]) -> Mapping[str, Any]:
        ...

    def cancel_order(self, order_id: str) -> Mapping[str, Any]:
        ...


def _map_status(raw_status: str) -> OrderStatus:
    normalized = raw_status.upper()
    if normalized in {"COMPLETE", "FILLED"}:
        return OrderStatus.FILLED
    if normalized in {"OPEN", "TRIGGER PENDING", "PENDING"}:
        return OrderStatus.PENDING
    if normalized in {"PARTIAL", "PARTIALLY_FILLED"}:
        return OrderStatus.PARTIAL
    return OrderStatus.REJECTED


class LiveBroker(BrokerPort):
    """Kite-compatible live broker adapter skeleton.

    This adapter keeps transport concerns behind `LiveOrderGateway` so the rest
    of the application remains independent from any broker SDK details.
    """

    def __init__(self, gateway: LiveOrderGateway) -> None:
        self.gateway = gateway

    def place_order(self, intent: OrderIntent) -> Fill:
        payload = {
            "tradingsymbol": intent.symbol,
            "transaction_type": intent.side.value,
            "quantity": intent.quantity,
            "order_type": intent.order_type.value,
            "price": intent.limit_price,
            "tag": intent.trade_id,
        }
        response = self.gateway.place_regular_order(payload)
        order_id = str(response.get("order_id", ""))
        if not order_id:
            raise ValueError("live_order_missing_order_id")

        order = self.get_order(order_id)
        if order is None:
            return Fill(
                order_id=order_id,
                trade_id=intent.trade_id,
                symbol=intent.symbol,
                quantity=0,
                price=intent.limit_price,
                timestamp=datetime.utcnow(),
            )
        return Fill(
            order_id=order_id,
            trade_id=order.trade_id,
            symbol=order.symbol,
            quantity=order.filled_quantity,
            price=order.avg_price,
            timestamp=datetime.utcnow(),
        )

    def get_order(self, order_id: str) -> Order | None:
        raw = self.gateway.get_order(order_id)
        if raw is None:
            return None
        return Order(
            order_id=str(raw.get("order_id", order_id)),
            trade_id=str(raw.get("tag", "")),
            symbol=str(raw.get("tradingsymbol", "")),
            side=OrderSide(str(raw.get("transaction_type", "BUY")).upper()),
            quantity=int(raw.get("quantity", 0)),
            filled_quantity=int(raw.get("filled_quantity", 0)),
            avg_price=float(raw.get("average_price", 0.0)),
            status=_map_status(str(raw.get("status", "REJECTED"))),
            created_at=datetime.utcnow(),
        )

    def modify_order(self, order_id: str, quantity: int, limit_price: float) -> Order:
        raw = self.gateway.modify_order(order_id, {"quantity": quantity, "price": limit_price})
        mapped = self.get_order(str(raw.get("order_id", order_id)))
        if mapped is None:
            raise ValueError("live_modify_order_not_found")
        return mapped

    def cancel_order(self, order_id: str) -> Order:
        raw = self.gateway.cancel_order(order_id)
        mapped = self.get_order(str(raw.get("order_id", order_id)))
        if mapped is None:
            raise ValueError("live_cancel_order_not_found")
        return mapped
