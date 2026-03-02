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
