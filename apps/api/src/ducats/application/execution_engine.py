from __future__ import annotations

from ducats.adapters.broker.interfaces import BrokerPort
from ducats.adapters.db.repository import TradingRepository
from ducats.application.oms import OrderManagementService
from ducats.domain.contracts import OrderIntent, OrderType, StrategySignal


class ExecutionEngine:
    def __init__(self, broker: BrokerPort, repository: TradingRepository) -> None:
        self.broker = broker
        self.repository = repository
        self.oms = OrderManagementService(broker=broker, repository=repository)

    def execute_signal(self, signal: StrategySignal, trade_id: str) -> float:
        if self.repository.trade_exists(trade_id):
            return 0.0
        intent = OrderIntent(
            trade_id=trade_id,
            symbol=signal.symbol,
            side=signal.side,
            quantity=signal.quantity,
            order_type=OrderType.LIMIT,
            limit_price=signal.limit_price,
        )
        fill = self.broker.place_order(intent)
        self.oms.persist_from_fill(fill, side=signal.side, quantity=signal.quantity)
        pnl = round((signal.limit_price - fill.price) * fill.quantity, 2)
        self.repository.save_trade_from_signal(signal, trade_id=trade_id, pnl=pnl)
        return pnl

    def reconcile(self) -> int:
        return self.oms.reconcile_open_orders()
