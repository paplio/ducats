export type Overview = {
  mode: string;
  capital: number;
  pnl: number;
  drawdown: number;
  kill_switch: boolean;
};

export type StrategyCard = {
  strategy_id: string;
  objective: string;
  status: string;
  potential_payoff: string;
  risk_limits: string;
};

export type TradeItem = {
  trade_id: string;
  strategy_id: string;
  symbol: string;
  side: string;
  quantity: number;
  price: number;
  pnl: number;
};

export type OrderItem = {
  order_id: string;
  trade_id: string;
  symbol: string;
  side: string;
  quantity: number;
  filled_quantity: number;
  avg_price: number;
  status: string;
};

export type LabItem = {
  experiment_id: string;
  strategy_id: string;
  sharpe: number;
  max_drawdown: number;
  net_pnl: number;
  total_signals: number;
  win_rate: number;
  status: string;
  requires_approval: boolean;
  notes: string;
  promoted: boolean;
};

export type PromotionProposalItem = {
  proposal_id: string;
  experiment_id: string;
  strategy_id: string;
  summary: string;
  risks: string;
  recommended_constraints: string;
  requires_human_approval: boolean;
  status: string;
};

export type SettingsResponse = {
  mode: string;
  kill_switch: boolean;
  max_loss_per_trade: number;
  max_daily_loss: number;
  max_trades_per_day: number;
  max_open_positions: number;
};

export type ApiError = {
  message: string;
};
