from __future__ import annotations

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class TradeIntent(str, Enum):
    NONE = "NONE"
    ENTER = "ENTER"
    EXIT = "EXIT"
    MODIFY = "MODIFY"


class OrderSide(str, Enum):
    BUY = "BUY"
    SELL = "SELL"


class OrderType(str, Enum):
    LIMIT = "LIMIT"
    MARKET = "MARKET"
    SL = "SL"
    SLM = "SL-M"


class StrategySignal(BaseModel):
    strategy_id: str
    trade_intent: TradeIntent
    symbol: str
    side: OrderSide
    quantity: int
    limit_price: float
    max_loss_inr: float = Field(ge=0)
    rationale: str


class OrderIntent(BaseModel):
    trade_id: str
    symbol: str
    side: OrderSide
    quantity: int
    order_type: OrderType
    limit_price: float


class OrderStatus(str, Enum):
    PENDING = "PENDING"
    PARTIAL = "PARTIAL"
    FILLED = "FILLED"
    REJECTED = "REJECTED"


class Order(BaseModel):
    order_id: str
    trade_id: str
    symbol: str
    side: OrderSide
    quantity: int
    filled_quantity: int
    avg_price: float
    status: OrderStatus
    created_at: datetime


class Fill(BaseModel):
    order_id: str
    trade_id: str
    symbol: str
    quantity: int
    price: float
    timestamp: datetime


class Position(BaseModel):
    symbol: str
    quantity: int
    avg_price: float
    unrealized_pnl: float
    realized_pnl: float


class RiskDecision(BaseModel):
    allowed: bool
    reason: str


class AccountState(BaseModel):
    daily_pnl: float
    open_positions: int
    trades_today: int
    kill_switch: bool = False


class RiskLimits(BaseModel):
    max_loss_per_trade: float
    max_daily_loss: float
    max_trades_per_day: int
    max_open_positions: int


class BacktestResult(BaseModel):
    experiment_id: str
    strategy_id: str
    sharpe: float
    max_drawdown: float
    net_pnl: float
    total_signals: int = 0
    win_rate: float = 0.0
    status: str = "COMPLETED"
    requires_approval: bool = True
    notes: str = ""
    config_json: str = "{}"
    promoted: bool = False


class ReplayBacktestConfig(BaseModel):
    strategy_id: str
    symbol: str
    max_signals: int = 20
    entry_slippage_bps: float = 5.0
    exit_slippage_bps: float = 5.0
    created_by: str = "system"


class PromotionProposal(BaseModel):
    proposal_id: str
    experiment_id: str
    strategy_id: str
    summary: str
    risks: str
    recommended_constraints: str
    requires_human_approval: bool = True
    status: str = "PENDING_REVIEW"
