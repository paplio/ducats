from __future__ import annotations

import json
import math
from statistics import mean, stdev
from uuid import uuid4

from ducats.adapters.db.repository import TradingRepository
from ducats.application.strategy_registry import build_default_registry
from ducats.application.strategy_runtime import StrategyRuntime
from ducats.domain.contracts import BacktestResult, ReplayBacktestConfig, TradeIntent
from ducats.domain.strategy import MarketSnapshot, StrategyContext


class BacktestReplayRunner:
    def __init__(self, repository: TradingRepository) -> None:
        self.repository = repository

    def run(self, config: ReplayBacktestConfig) -> BacktestResult:
        snapshots = self.repository.list_market_snapshots(symbol=config.symbol, limit=2000)
        if len(snapshots) < 2:
            return BacktestResult(
                experiment_id=f"exp-{uuid4().hex[:8]}",
                strategy_id=config.strategy_id,
                sharpe=0.0,
                max_drawdown=0.0,
                net_pnl=0.0,
                total_signals=0,
                win_rate=0.0,
                status="COMPLETED",
                requires_approval=True,
                notes="Insufficient snapshots for replay.",
                config_json=config.model_dump_json(),
                promoted=False,
            )

        runtime = StrategyRuntime(
            registry=build_default_registry(),
            active_strategy_id=config.strategy_id,
            context=StrategyContext(symbol_universe=[config.symbol], initial_capital=20000.0, config={}),
        )

        realized_pnls: list[float] = []
        signal_count = 0
        wins = 0

        for idx in range(len(snapshots) - 1):
            if signal_count >= config.max_signals:
                break
            current = snapshots[idx]
            nxt = snapshots[idx + 1]
            signal = runtime.on_market_data(MarketSnapshot(symbol=current.symbol, ltp=current.ltp))
            if signal.trade_intent != TradeIntent.ENTER or signal.quantity <= 0:
                continue

            signal_count += 1
            side_mul = 1.0 if signal.side.value == "BUY" else -1.0
            entry = signal.limit_price * (1 + side_mul * config.entry_slippage_bps / 10000)
            exit_price = nxt.ltp * (1 - side_mul * config.exit_slippage_bps / 10000)
            pnl = round((exit_price - entry) * signal.quantity * side_mul, 2)
            realized_pnls.append(pnl)
            if pnl > 0:
                wins += 1

        net_pnl = round(sum(realized_pnls), 2)
        win_rate = round(wins / signal_count, 4) if signal_count > 0 else 0.0
        sharpe = self._compute_sharpe(realized_pnls)
        max_drawdown = self._compute_max_drawdown(realized_pnls)
        promoted = self._is_promotion_candidate(
            net_pnl=net_pnl,
            sharpe=sharpe,
            max_drawdown=max_drawdown,
            win_rate=win_rate,
            total_signals=signal_count,
        )

        return BacktestResult(
            experiment_id=f"exp-{uuid4().hex[:8]}",
            strategy_id=config.strategy_id,
            sharpe=sharpe,
            max_drawdown=max_drawdown,
            net_pnl=net_pnl,
            total_signals=signal_count,
            win_rate=win_rate,
            status="COMPLETED",
            requires_approval=True,
            notes=f"Replay run with {signal_count} entries.",
            config_json=json.dumps(config.model_dump()),
            promoted=promoted,
        )

    def _compute_sharpe(self, realized_pnls: list[float]) -> float:
        if len(realized_pnls) < 2:
            return 0.0
        pnl_mean = mean(realized_pnls)
        pnl_std = stdev(realized_pnls)
        if pnl_std == 0:
            return 0.0
        return round((pnl_mean / pnl_std) * math.sqrt(len(realized_pnls)), 4)

    def _compute_max_drawdown(self, realized_pnls: list[float]) -> float:
        equity = 0.0
        peak = 0.0
        min_dd = 0.0
        for pnl in realized_pnls:
            equity += pnl
            peak = max(peak, equity)
            min_dd = min(min_dd, equity - peak)
        return round(min_dd, 2)

    def _is_promotion_candidate(
        self,
        net_pnl: float,
        sharpe: float,
        max_drawdown: float,
        win_rate: float,
        total_signals: int,
    ) -> bool:
        if net_pnl <= 0 or max_drawdown < -1500:
            return False
        return sharpe >= 0.8 or (win_rate >= 0.65 and total_signals >= 3)
