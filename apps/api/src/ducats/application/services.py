from __future__ import annotations

from ducats.adapters.broker.paper import PaperBroker
from ducats.adapters.db.repository import TradingRepository
from ducats.adapters.market_data.provider import StaticMarketDataProvider
from ducats.application.execution_engine import ExecutionEngine
from ducats.application.risk_engine import RiskEngine
from ducats.application.strategy_lab import StrategyLab
from ducats.domain.strategy import DummyMomentumStrategy


class TradingService:
    def __init__(self, repository: TradingRepository) -> None:
        self.repository = repository
        self.strategy = DummyMomentumStrategy()
        self.market_data = StaticMarketDataProvider(price_map={"NSE:NIFTY": 22500.0})
        self.risk_engine = RiskEngine()
        self.execution_engine = ExecutionEngine(PaperBroker(), repository)

    def run_smoke_trade(self) -> dict[str, str | float | bool]:
        snapshot = self.market_data.get_snapshot("NSE:NIFTY")
        signal = self.strategy.on_market_data(snapshot)
        decision = self.risk_engine.validate_signal(
            signal=signal,
            daily_pnl=0.0,
            open_positions=0,
            trades_today=0,
        )
        if not decision.allowed:
            return {"executed": False, "reason": decision.reason, "pnl": 0.0}
        trade_id = "trade-smoke-001"
        pnl = self.execution_engine.execute_signal(signal, trade_id=trade_id)
        self.repository.save_overview(mode="paper", capital=20000.0, pnl=pnl, drawdown=0.0, kill_switch=False)
        return {"executed": True, "reason": "ok", "pnl": pnl}


class LabService:
    def __init__(self, repository: TradingRepository) -> None:
        self.lab = StrategyLab(repository)

    def run_once(self) -> None:
        self.lab.run_after_hours_backtest(strategy_id="dummy_momentum_v1")
