import type { Overview, StrategyCard } from "./components/types";

const apiBase = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

async function fetchJSON<T>(path: string): Promise<T> {
  const response = await fetch(`${apiBase}${path}`, { cache: "no-store" });
  if (!response.ok) {
    throw new Error(`Failed to fetch ${path}`);
  }
  return response.json() as Promise<T>;
}

export default async function Page() {
  const [overview, strategies] = await Promise.all([
    fetchJSON<Overview>("/api/overview"),
    fetchJSON<StrategyCard[]>("/api/strategies")
  ]);

  return (
    <main>
      <h1>Ducats</h1>
      <div className="grid">
        <section className="card">
          <div className="label">Mode</div>
          <div className="value">{overview.mode.toUpperCase()}</div>
        </section>
        <section className="card">
          <div className="label">Capital</div>
          <div className="value">INR {overview.capital.toFixed(2)}</div>
        </section>
        <section className="card">
          <div className="label">P&L</div>
          <div className="value">INR {overview.pnl.toFixed(2)}</div>
        </section>
        <section className="card">
          <div className="label">Kill Switch</div>
          <div className="value">{overview.kill_switch ? "ON" : "OFF"}</div>
        </section>
      </div>
      <section className="strategy card">
        <div className="label">Strategy</div>
        <div className="title">{strategies[0]?.strategy_id ?? "No strategy"}</div>
        <p>{strategies[0]?.objective ?? "No objective"}</p>
        <p>
          <strong>Payoff:</strong> {strategies[0]?.potential_payoff ?? "-"}
        </p>
      </section>
    </main>
  );
}
