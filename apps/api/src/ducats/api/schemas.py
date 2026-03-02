from pydantic import BaseModel


class OverviewResponse(BaseModel):
    mode: str
    capital: float
    pnl: float
    drawdown: float
    kill_switch: bool


class StrategyCard(BaseModel):
    strategy_id: str
    objective: str
    status: str
    potential_payoff: str
    risk_limits: str


class TradeItem(BaseModel):
    trade_id: str
    strategy_id: str
    symbol: str
    side: str
    quantity: int
    price: float
    pnl: float


class OrderItem(BaseModel):
    order_id: str
    trade_id: str
    symbol: str
    side: str
    quantity: int
    filled_quantity: int
    avg_price: float
    status: str


class LabItem(BaseModel):
    experiment_id: str
    strategy_id: str
    sharpe: float
    max_drawdown: float
    net_pnl: float
    total_signals: int
    win_rate: float
    status: str
    requires_approval: bool
    notes: str
    promoted: bool


class PromotionProposalItem(BaseModel):
    proposal_id: str
    experiment_id: str
    strategy_id: str
    summary: str
    risks: str
    recommended_constraints: str
    requires_human_approval: bool
    status: str


class SettingsResponse(BaseModel):
    mode: str
    kill_switch: bool
    max_loss_per_trade: float
    max_daily_loss: float
    max_trades_per_day: int
    max_open_positions: int


class InstrumentItem(BaseModel):
    exchange: str
    tradingsymbol: str
    instrument_token: int
    lot_size: int
    tick_size: float
    expiry: str | None
    strike: float | None
    instrument_type: str


class FeatureItem(BaseModel):
    symbol: str
    mid_price: float
    spread_bps: float
    return_1: float
