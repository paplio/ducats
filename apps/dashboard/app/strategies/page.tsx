import Link from "next/link";
import { getStrategies } from "../lib/api";
import { EmptyState, PageHeader, Panel } from "../components/ui";

export const dynamic = "force-dynamic";

export default async function StrategiesPage() {
  const strategies = await getStrategies();

  return (
    <>
      <PageHeader
        title="Strategies"
        subtitle="Registered strategy plugins with current status, objective, and risk boundaries."
      />
      <Panel title="Strategy Registry">
        {strategies.length === 0 ? (
          <EmptyState text="No strategy modules loaded." />
        ) : (
          <ul className="list">
            {strategies.map((s) => (
              <li key={s.strategy_id}>
                <Link href={`/strategies/${encodeURIComponent(s.strategy_id)}`} className="listItem">
                  <div style={{ display: "flex", justifyContent: "space-between", gap: "0.5rem" }}>
                    <strong>{s.strategy_id}</strong>
                    <span className={`badge ${s.status === "ACTIVE" ? "ok" : "warn"}`}>{s.status}</span>
                  </div>
                  <p>{s.objective}</p>
                  <small>{s.risk_limits}</small>
                </Link>
              </li>
            ))}
          </ul>
        )}
      </Panel>
    </>
  );
}
