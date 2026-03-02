from ducats.adapters.broker.paper import PaperBroker
from ducats.domain.contracts import OrderIntent, OrderSide, OrderType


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
