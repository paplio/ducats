import Link from "next/link";
import { getLabRuns, getStrategies, getTrades } from "../../lib/api";
import { inr, pct, signClass } from "../../lib/format";
import { EmptyState, PageHeader, Panel } from "../../components/ui";

export const dynamic = "force-dynamic";

export default async function StrategyDetailPage({
  params
}: {
  params: Promise<{ strategyId: string }>;
}) {
  const { strategyId } = await params;
  const decoded = decodeURIComponent(strategyId);

  const [strategies, trades, runs] = await Promise.all([getStrategies(), getTrades(), getLabRuns()]);

  const strategy = strategies.find((item) => item.strategy_id === decoded);
  const strategyTrades = trades.filter((item) => item.strategy_id === decoded);
  const strategyRuns = runs.filter((item) => item.strategy_id === decoded);

  if (!strategy) {
    return (
      <>
        <PageHeader title="Strategy Not Found" subtitle={`No module matched \"${decoded}\".`} />
        <Panel title="Actions">
          <Link href="/strategies" className="btn">
            Back to Strategies
          </Link>
        </Panel>
      </>
    );
  }

  return (
    <>
      <PageHeader title={strategy.strategy_id} subtitle={strategy.objective} />
      <div className="grid split">
        <Panel title="Definition">
          <dl className="keyValue">
            <dt>Status</dt>
            <dd>
              <span className={`badge ${strategy.status === "ACTIVE" ? "ok" : "warn"}`}>{strategy.status}</span>
            </dd>
            <dt>Payoff</dt>
            <dd>{strategy.potential_payoff}</dd>
            <dt>Risk Limits</dt>
            <dd>{strategy.risk_limits}</dd>
          </dl>
        </Panel>
        <Panel title="Performance Snapshot">
          {strategyRuns.length === 0 ? (
            <EmptyState text="No lab runs yet for this strategy." />
          ) : (
            <div className="stack">
              {strategyRuns.slice(0, 3).map((run) => (
                <div key={run.experiment_id} className="listItem">
                  <strong>{run.experiment_id}</strong>
                  <p>
                    Sharpe {run.sharpe} | Win rate {pct(run.win_rate)}
                  </p>
                  <p>
                    Net <span className={signClass(run.net_pnl)}>{inr(run.net_pnl)}</span> | DD {inr(run.max_drawdown)}
                  </p>
                </div>
              ))}
            </div>
          )}
        </Panel>
      </div>
      <Panel title="Recent Trades" >
        {strategyTrades.length === 0 ? (
          <EmptyState text="No trades recorded for this strategy." />
        ) : (
          <div className="tableWrap">
            <table>
              <thead>
                <tr>
                  <th>Trade</th>
                  <th>Side</th>
                  <th>Qty</th>
                  <th>Price</th>
                  <th>P&L</th>
                </tr>
              </thead>
              <tbody>
                {strategyTrades.slice(0, 12).map((trade) => (
                  <tr key={trade.trade_id}>
                    <td>{trade.trade_id}</td>
                    <td>{trade.side}</td>
                    <td>{trade.quantity}</td>
                    <td>{inr(trade.price)}</td>
                    <td className={signClass(trade.pnl)}>{inr(trade.pnl)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Panel>
    </>
  );
}
