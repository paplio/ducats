import { getOrders, getTrades } from "../lib/api";
import { inr, signClass } from "../lib/format";
import { EmptyState, PageHeader, Panel } from "../components/ui";

export const dynamic = "force-dynamic";

export default async function TradesPage({
  searchParams
}: {
  searchParams: Promise<{ status?: string }>;
}) {
  const { status } = await searchParams;
  const [trades, orders] = await Promise.all([getTrades(), getOrders()]);
  const filteredOrders = status ? orders.filter((order) => order.status === status) : orders;

  return (
    <>
      <PageHeader
        title="Trades"
        subtitle="Executed trade records and order lifecycle state for reconciliation and audits."
      />
      <div className="controls">
        <a className="btn" href="/trades">
          All
        </a>
        <a className="btn" href="/trades?status=PENDING">
          Pending
        </a>
        <a className="btn" href="/trades?status=PARTIAL">
          Partial
        </a>
        <a className="btn" href="/trades?status=FILLED">
          Filled
        </a>
      </div>
      <div className="grid split" style={{ marginTop: "0.8rem" }}>
        <Panel title="Trades">
          {trades.length === 0 ? (
            <EmptyState text="No trades in the ledger." />
          ) : (
            <div className="tableWrap">
              <table>
                <thead>
                  <tr>
                    <th>Trade</th>
                    <th>Strategy</th>
                    <th>Symbol</th>
                    <th>Side</th>
                    <th>Qty</th>
                    <th>Price</th>
                    <th>P&L</th>
                  </tr>
                </thead>
                <tbody>
                  {trades.map((trade) => (
                    <tr key={trade.trade_id}>
                      <td>{trade.trade_id}</td>
                      <td>{trade.strategy_id}</td>
                      <td>{trade.symbol}</td>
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

        <Panel title="Orders">
          {filteredOrders.length === 0 ? (
            <EmptyState text="No matching orders for this filter." />
          ) : (
            <div className="tableWrap">
              <table>
                <thead>
                  <tr>
                    <th>Order</th>
                    <th>Trade</th>
                    <th>Status</th>
                    <th>Fill</th>
                    <th>Avg</th>
                  </tr>
                </thead>
                <tbody>
                  {filteredOrders.map((order) => (
                    <tr key={order.order_id}>
                      <td>{order.order_id}</td>
                      <td>{order.trade_id}</td>
                      <td>{order.status}</td>
                      <td>
                        {order.filled_quantity}/{order.quantity}
                      </td>
                      <td>{inr(order.avg_price)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </Panel>
      </div>
    </>
  );
}
