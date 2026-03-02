from __future__ import annotations

from uuid import uuid4

from ducats.adapters.db.repository import TradingRepository
from ducats.domain.contracts import BacktestResult


class StrategyLab:
    def __init__(self, repository: TradingRepository) -> None:
        self.repository = repository

    def run_after_hours_backtest(self, strategy_id: str) -> BacktestResult:
        result = BacktestResult(
            experiment_id=f"exp-{uuid4().hex[:8]}",
            strategy_id=strategy_id,
            sharpe=0.82,
            max_drawdown=-1500.0,
            net_pnl=2400.0,
            promoted=False,
        )
        self.repository.save_backtest_result(result)
        return result
