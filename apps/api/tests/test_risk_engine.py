from ducats.application.risk_engine import RiskEngine
from ducats.domain.contracts import OrderSide, StrategySignal, TradeIntent


def _signal(max_loss: float = 100.0) -> StrategySignal:
    return StrategySignal(
        strategy_id="s1",
        trade_intent=TradeIntent.ENTER,
        symbol="NSE:NIFTY",
        side=OrderSide.BUY,
        quantity=1,
        limit_price=100.0,
        max_loss_inr=max_loss,
        rationale="test",
    )


def test_risk_allows_valid_signal() -> None:
    decision = RiskEngine().validate_signal(_signal(), daily_pnl=0.0, open_positions=0, trades_today=0)
    assert decision.allowed is True


def test_risk_blocks_max_loss() -> None:
    decision = RiskEngine().validate_signal(_signal(max_loss=999999), daily_pnl=0.0, open_positions=0, trades_today=0)
    assert decision.allowed is False
    assert decision.reason == "max_loss_per_trade_exceeded"
