import { getOrders, getOverview, getStrategies, getTrades } from "../lib/api";
import { inr, signClass } from "../lib/format";
import { EmptyState, PageHeader, Panel, StatCard } from "../components/ui";

export const dynamic = "force-dynamic";

export default async function OverviewPage() {
  const [overview, strategies, trades, orders] = await Promise.all([
    getOverview(),
    getStrategies(),
    getTrades(),
    getOrders()
  ]);

  const dayTrades = trades.length;
  const openOrders = orders.filter((o) => o.status === "PENDING" || o.status === "PARTIAL").length;

  return (
    <>
      <PageHeader
        title="Overview"
        subtitle="Live status of capital, trade activity, and execution health across the stack."
      />
      <div className="grid kpi">
        <StatCard label="Mode" value={overview.mode.toUpperCase()} />
        <StatCard label="Capital" value={inr(overview.capital)} />
        <StatCard label="P&L" value={<span className={signClass(overview.pnl)}>{inr(overview.pnl)}</span>} />
        <StatCard label="Drawdown" value={<span className={signClass(overview.drawdown)}>{inr(overview.drawdown)}</span>} />
        <StatCard label="Trades" value={dayTrades} />
        <StatCard label="Open Orders" value={openOrders} />
      </div>

      <div className="grid split" style={{ marginTop: "0.9rem" }}>
        <Panel title="Recent Trades">
          {trades.length === 0 ? (
            <EmptyState text="No trades available yet." />
          ) : (
            <div className="tableWrap">
              <table>
                <thead>
                  <tr>
                    <th>Trade</th>
                    <th>Strategy</th>
                    <th>Side</th>
                    <th>Qty</th>
                    <th>Price</th>
                    <th>P&L</th>
                  </tr>
                </thead>
                <tbody>
                  {trades.slice(0, 8).map((t) => (
                    <tr key={t.trade_id}>
                      <td>{t.trade_id}</td>
                      <td>{t.strategy_id}</td>
                      <td>{t.side}</td>
                      <td>{t.quantity}</td>
                      <td>{inr(t.price)}</td>
                      <td className={signClass(t.pnl)}>{inr(t.pnl)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </Panel>

        <Panel title="Strategy Health">
          {strategies.length === 0 ? (
            <EmptyState text="No strategies registered." />
          ) : (
            <ul className="list">
              {strategies.map((s) => (
                <li key={s.strategy_id} className="listItem">
                  <strong>{s.strategy_id}</strong>
                  <p>{s.objective}</p>
                  <span className={`badge ${s.status === "ACTIVE" ? "ok" : "warn"}`}>{s.status}</span>
                </li>
              ))}
            </ul>
          )}
        </Panel>
      </div>
    </>
  );
}
