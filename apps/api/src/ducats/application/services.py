from __future__ import annotations

from ducats.adapters.broker.paper import PaperBroker
from ducats.adapters.db.repository import TradingRepository
from ducats.adapters.market_data.ingestion import MarketDataIngestionService
from ducats.adapters.market_data.provider import StaticMarketDataProvider
from ducats.application.execution_engine import ExecutionEngine
from ducats.application.risk_engine import RiskEngine
from ducats.application.strategy_lab import StrategyLab
from ducats.application.strategy_registry import StrategyRegistry, build_default_registry
from ducats.application.strategy_runtime import StrategyRuntime
from ducats.domain.contracts import AccountState
from ducats.domain.market_data import InstrumentDefinition
from ducats.domain.strategy import StrategyContext


class TradingService:
    def __init__(
        self,
        repository: TradingRepository,
        registry: StrategyRegistry | None = None,
        active_strategy_id: str = "dummy_momentum_v1",
    ) -> None:
        self.repository = repository
        self.registry = registry or build_default_registry()
        self.runtime = StrategyRuntime(
            registry=self.registry,
            active_strategy_id=active_strategy_id,
            context=StrategyContext(symbol_universe=["NSE:NIFTY"], initial_capital=20000.0, config={}),
        )
        self.market_data = StaticMarketDataProvider(price_map={"NSE:NIFTY": 22500.0})
        self.market_ingestion = MarketDataIngestionService(repository)
        self.risk_engine = RiskEngine()
        self.execution_engine = ExecutionEngine(PaperBroker(), repository)

    def run_smoke_trade(self) -> dict[str, str | float | bool]:
        self.repository.save_instruments(
            [
                InstrumentDefinition(
                    exchange="NSE",
                    tradingsymbol="NSE:NIFTY",
                    instrument_token=256265,
                    lot_size=65,
                    tick_size=0.05,
                    instrument_type="INDEX",
                )
            ]
        )
        self.market_ingestion.ingest_snapshot(self.market_data.get_quote_snapshot("NSE:NIFTY"))
        snapshot = self.market_data.get_snapshot("NSE:NIFTY")
        signal = self.runtime.on_market_data(snapshot)
        limits = self.risk_engine.build_default_limits()
        decision = self.risk_engine.validate_signal(
            signal=signal,
            account_state=AccountState(
                daily_pnl=0.0,
                open_positions=0,
                trades_today=self.repository.count_trades_today(),
                kill_switch=False,
            ),
            limits=limits,
        )
        if not decision.allowed:
            return {"executed": False, "reason": decision.reason, "pnl": 0.0}
        trade_id = "trade-smoke-001"
        pnl = self.execution_engine.execute_signal(signal, trade_id=trade_id)
        _ = self.execution_engine.reconcile()
        self.repository.save_overview(mode="paper", capital=20000.0, pnl=pnl, drawdown=0.0, kill_switch=False)
        return {"executed": True, "reason": "ok", "pnl": pnl}

    def list_strategies(self) -> list[dict[str, str]]:
        return [
            {
                "strategy_id": strategy.metadata.strategy_id,
                "objective": strategy.metadata.objective,
                "status": "ACTIVE" if strategy.metadata.strategy_id == self.runtime.active_strategy_id else "READY",
                "potential_payoff": "Configurable directional upside with capped premium risk",
                "risk_limits": strategy.metadata.risk_limits,
            }
            for strategy in self.registry.list()
        ]


class LabService:
    def __init__(self, repository: TradingRepository) -> None:
        self.lab = StrategyLab(repository)

    def run_once(self) -> None:
        self.lab.run_after_hours_backtest(strategy_id="dummy_momentum_v1")
