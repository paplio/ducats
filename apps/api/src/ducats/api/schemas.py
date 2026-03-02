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


class LabItem(BaseModel):
    experiment_id: str
    strategy_id: str
    sharpe: float
    max_drawdown: float
    net_pnl: float
    promoted: bool


class SettingsResponse(BaseModel):
    mode: str
    kill_switch: bool
    max_loss_per_trade: float
    max_daily_loss: float
    max_trades_per_day: int
    max_open_positions: int
