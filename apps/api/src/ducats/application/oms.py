from __future__ import annotations

from ducats.adapters.broker.interfaces import BrokerPort
from ducats.adapters.db.repository import TradingRepository
from ducats.domain.contracts import Fill, Order, OrderSide, OrderStatus


class OrderManagementService:
    def __init__(self, broker: BrokerPort, repository: TradingRepository) -> None:
        self.broker = broker
        self.repository = repository

    def persist_from_fill(self, fill: Fill, side: OrderSide, quantity: int) -> None:
        inferred_status = OrderStatus.FILLED if fill.quantity >= quantity else OrderStatus.PARTIAL
        self.repository.save_order(
            Order(
                order_id=fill.order_id,
                trade_id=fill.trade_id,
                symbol=fill.symbol,
                side=side,
                quantity=quantity,
                filled_quantity=fill.quantity,
                avg_price=fill.price,
                status=inferred_status,
                created_at=fill.timestamp,
            )
        )

    def reconcile_open_orders(self) -> int:
        updated = 0
        for order in self.repository.list_open_orders():
            broker_order = self.broker.get_order(order.order_id)
            if broker_order is None:
                continue
            self.repository.save_order(
                Order(
                    order_id=broker_order.order_id,
                    trade_id=broker_order.trade_id,
                    symbol=broker_order.symbol,
                    side=broker_order.side,
                    quantity=broker_order.quantity,
                    filled_quantity=broker_order.filled_quantity,
                    avg_price=broker_order.avg_price,
                    status=broker_order.status,
                    created_at=broker_order.created_at,
                )
            )
            updated += 1
        return updated
