from __future__ import annotations

from uuid import uuid4

from ducats.adapters.db.repository import TradingRepository
from ducats.application.backtest_runner import BacktestReplayRunner
from ducats.domain.contracts import BacktestResult, PromotionProposal, ReplayBacktestConfig


class StrategyLab:
    def __init__(self, repository: TradingRepository) -> None:
        self.repository = repository
        self.runner = BacktestReplayRunner(repository)

    def run_after_hours_backtest(self, strategy_id: str, symbol: str = "NSE:NIFTY") -> BacktestResult:
        config = ReplayBacktestConfig(strategy_id=strategy_id, symbol=symbol)
        result, proposal = self.run_replay(config)
        if proposal is not None:
            self.repository.save_promotion_proposal(proposal)
        return result

    def run_replay(self, config: ReplayBacktestConfig) -> tuple[BacktestResult, PromotionProposal | None]:
        result = self.runner.run(config)
        self.repository.save_backtest_result(result)
        proposal = self._build_proposal(result)
        return result, proposal

    def _build_proposal(self, result: BacktestResult) -> PromotionProposal | None:
        if not result.promoted:
            return None
        return PromotionProposal(
            proposal_id=f"prop-{uuid4().hex[:8]}",
            experiment_id=result.experiment_id,
            strategy_id=result.strategy_id,
            summary=(
                f"Promotion candidate with sharpe={result.sharpe}, "
                f"net_pnl={result.net_pnl}, max_drawdown={result.max_drawdown}."
            ),
            risks="Replay assumptions may underestimate slippage and regime shifts.",
            recommended_constraints=(
                "Keep paper mode only, max loss/trade <= 500 INR, and require manual approval before live."
            ),
            requires_human_approval=True,
            status="PENDING_REVIEW",
        )
