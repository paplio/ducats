from __future__ import annotations

from ducats.config import settings
from ducats.domain.contracts import RiskDecision, StrategySignal, TradeIntent


class RiskEngine:
    def validate_signal(
        self,
        signal: StrategySignal,
        daily_pnl: float,
        open_positions: int,
        trades_today: int,
    ) -> RiskDecision:
        if settings.kill_switch:
            return RiskDecision(allowed=False, reason="kill_switch_enabled")
        if signal.trade_intent != TradeIntent.ENTER:
            return RiskDecision(allowed=False, reason="unsupported_trade_intent")
        if signal.max_loss_inr > settings.max_loss_per_trade:
            return RiskDecision(allowed=False, reason="max_loss_per_trade_exceeded")
        if daily_pnl <= -settings.max_daily_loss:
            return RiskDecision(allowed=False, reason="max_daily_loss_exceeded")
        if trades_today >= settings.max_trades_per_day:
            return RiskDecision(allowed=False, reason="max_trades_per_day_exceeded")
        if open_positions >= settings.max_open_positions:
            return RiskDecision(allowed=False, reason="max_open_positions_exceeded")
        return RiskDecision(allowed=True, reason="ok")
