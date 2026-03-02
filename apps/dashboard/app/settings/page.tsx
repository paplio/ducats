import { getSettings } from "../lib/api";
import { inr } from "../lib/format";
import { PageHeader, Panel, StatCard } from "../components/ui";

export const dynamic = "force-dynamic";

export default async function SettingsPage() {
  const settings = await getSettings();

  return (
    <>
      <PageHeader
        title="Settings"
        subtitle="Risk envelope and mode controls. Mutations are intentionally disabled in this scaffold build."
      />

      <div className="grid kpi">
        <StatCard label="Mode" value={settings.mode.toUpperCase()} />
        <StatCard label="Kill Switch" value={settings.kill_switch ? "ON" : "OFF"} />
        <StatCard label="Max Loss / Trade" value={inr(settings.max_loss_per_trade)} />
        <StatCard label="Max Daily Loss" value={inr(settings.max_daily_loss)} />
        <StatCard label="Max Trades / Day" value={settings.max_trades_per_day} />
        <StatCard label="Max Open Positions" value={settings.max_open_positions} />
      </div>

      <div className="grid split" style={{ marginTop: "0.9rem" }}>
        <Panel title="Execution Mode">
          <p>Current mode is read-only from backend config for safety.</p>
          <div className="controls">
            <button className="btn" type="button" disabled>
              Switch to Paper
            </button>
            <button className="btn" type="button" disabled>
              Switch to Live
            </button>
          </div>
        </Panel>

        <Panel title="Emergency Controls">
          <p>Kill switch toggle endpoint is intentionally not exposed in this phase.</p>
          <div className="controls">
            <button className="btn" type="button" disabled>
              Enable Kill Switch
            </button>
            <button className="btn" type="button" disabled>
              Disable Kill Switch
            </button>
          </div>
        </Panel>
      </div>
    </>
  );
}
