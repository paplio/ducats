from ducats.application.risk_engine import RiskEngine
from ducats.domain.contracts import AccountState, OrderSide, RiskLimits, StrategySignal, TradeIntent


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
    decision = RiskEngine().validate_signal(
        _signal(),
        account_state=AccountState(daily_pnl=0.0, open_positions=0, trades_today=0, kill_switch=False),
        limits=RiskLimits(
            max_loss_per_trade=1000.0,
            max_daily_loss=2000.0,
            max_trades_per_day=5,
            max_open_positions=3,
        ),
    )
    assert decision.allowed is True


def test_risk_blocks_max_loss() -> None:
    decision = RiskEngine().validate_signal(
        _signal(max_loss=999999),
        account_state=AccountState(daily_pnl=0.0, open_positions=0, trades_today=0, kill_switch=False),
        limits=RiskLimits(
            max_loss_per_trade=1000.0,
            max_daily_loss=2000.0,
            max_trades_per_day=5,
            max_open_positions=3,
        ),
    )
    assert decision.allowed is False
    assert decision.reason == "max_loss_per_trade_exceeded"


def test_risk_blocks_kill_switch() -> None:
    decision = RiskEngine().validate_signal(
        _signal(),
        account_state=AccountState(daily_pnl=0.0, open_positions=0, trades_today=0, kill_switch=True),
        limits=RiskLimits(
            max_loss_per_trade=1000.0,
            max_daily_loss=2000.0,
            max_trades_per_day=5,
            max_open_positions=3,
        ),
    )
    assert decision.allowed is False
    assert decision.reason == "kill_switch_enabled"
