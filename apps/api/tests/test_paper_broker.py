from ducats.adapters.broker.paper import PaperBroker
from ducats.domain.contracts import OrderIntent, OrderSide, OrderStatus, OrderType


def test_paper_broker_applies_slippage_and_partial_fill() -> None:
    broker = PaperBroker(slippage_bps=10, partial_fill_ratio=0.5)
    fill = broker.place_order(
        OrderIntent(
            trade_id="t1",
            symbol="NSE:NIFTY",
            side=OrderSide.BUY,
            quantity=4,
            order_type=OrderType.LIMIT,
            limit_price=100,
        )
    )
    assert fill.quantity == 2
    assert fill.price == 100.1
    stored = broker.get_order(fill.order_id)
    assert stored is not None
    assert stored.status == OrderStatus.PARTIAL


def test_paper_broker_modify_and_cancel() -> None:
    broker = PaperBroker(slippage_bps=0, partial_fill_ratio=1.0)
    fill = broker.place_order(
        OrderIntent(
            trade_id="t1",
            symbol="NSE:NIFTY",
            side=OrderSide.BUY,
            quantity=1,
            order_type=OrderType.LIMIT,
            limit_price=100,
        )
    )
    updated = broker.modify_order(fill.order_id, quantity=2, limit_price=101.0)
    assert updated.quantity == 2
    assert updated.avg_price == 101.0

    cancelled = broker.cancel_order(fill.order_id)
    assert cancelled.status == OrderStatus.REJECTED
