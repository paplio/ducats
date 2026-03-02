from ducats.domain.contracts import OrderSide, StrategySignal, TradeIntent


def test_strategy_signal_schema() -> None:
    signal = StrategySignal(
        strategy_id="s1",
        trade_intent=TradeIntent.ENTER,
        symbol="NSE:NIFTY",
        side=OrderSide.BUY,
        quantity=1,
        limit_price=100.0,
        max_loss_inr=50.0,
        rationale="test",
    )
    assert signal.symbol == "NSE:NIFTY"
    assert signal.max_loss_inr == 50.0
