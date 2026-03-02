from __future__ import annotations

from ducats.config import settings
from ducats.domain.contracts import AccountState, RiskDecision, RiskLimits, StrategySignal, TradeIntent


class RiskEngine:
    def build_default_limits(self) -> RiskLimits:
        return RiskLimits(
            max_loss_per_trade=settings.max_loss_per_trade,
            max_daily_loss=settings.max_daily_loss,
            max_trades_per_day=settings.max_trades_per_day,
            max_open_positions=settings.max_open_positions,
        )

    def validate_signal(
        self,
        signal: StrategySignal,
        account_state: AccountState,
        limits: RiskLimits,
    ) -> RiskDecision:
        if settings.kill_switch or account_state.kill_switch:
            return RiskDecision(allowed=False, reason="kill_switch_enabled")
        if signal.trade_intent != TradeIntent.ENTER:
            return RiskDecision(allowed=False, reason="unsupported_trade_intent")
        if signal.max_loss_inr > limits.max_loss_per_trade:
            return RiskDecision(allowed=False, reason="max_loss_per_trade_exceeded")
        if account_state.daily_pnl <= -limits.max_daily_loss:
            return RiskDecision(allowed=False, reason="max_daily_loss_exceeded")
        if account_state.trades_today >= limits.max_trades_per_day:
            return RiskDecision(allowed=False, reason="max_trades_per_day_exceeded")
        if account_state.open_positions >= limits.max_open_positions:
            return RiskDecision(allowed=False, reason="max_open_positions_exceeded")
        return RiskDecision(allowed=True, reason="ok")
