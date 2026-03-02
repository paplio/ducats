from __future__ import annotations

from datetime import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from ducats.adapters.db.models import Base
from ducats.adapters.db.repository import TradingRepository
from ducats.application.oms import OrderManagementService
from ducats.domain.contracts import Fill, Order, OrderIntent, OrderSide, OrderStatus


class ReconcilingBroker:
    def __init__(self) -> None:
        self._order = Order(
            order_id="order-1",
            trade_id="trade-1",
            symbol="NSE:NIFTY",
            side=OrderSide.BUY,
            quantity=2,
            filled_quantity=2,
            avg_price=101.0,
            status=OrderStatus.FILLED,
            created_at=datetime.utcnow(),
        )

    def place_order(self, intent: OrderIntent) -> Fill:  # pragma: no cover - unused for this test
        raise NotImplementedError

    def get_order(self, order_id: str) -> Order | None:
        if order_id != self._order.order_id:
            return None
        return self._order

    def modify_order(self, order_id: str, quantity: int, limit_price: float) -> Order:
        raise NotImplementedError

    def cancel_order(self, order_id: str) -> Order:
        raise NotImplementedError


def test_oms_reconcile_updates_partial_order() -> None:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    with Session(engine) as db:
        repo = TradingRepository(db)
        oms = OrderManagementService(broker=ReconcilingBroker(), repository=repo)
        oms.persist_from_fill(
            Fill(
                order_id="order-1",
                trade_id="trade-1",
                symbol="NSE:NIFTY",
                quantity=1,
                price=100,
                timestamp=datetime.utcnow(),
            ),
            side=OrderSide.BUY,
            quantity=2,
        )
        before = repo.get_order("order-1")
        assert before is not None
        assert before.status == OrderStatus.PARTIAL.value

        updated = oms.reconcile_open_orders()
        assert updated == 1
        after = repo.get_order("order-1")
        assert after is not None
        assert after.status == OrderStatus.FILLED.value
        assert after.filled_quantity == 2
