import { getLabProposals, getLabRuns } from "../lib/api";
import { inr, pct, signClass } from "../lib/format";
import { EmptyState, PageHeader, Panel } from "../components/ui";

export const dynamic = "force-dynamic";

export default async function LabPage() {
  const [runs, proposals] = await Promise.all([getLabRuns(), getLabProposals()]);

  return (
    <>
      <PageHeader
        title="Strategy Lab"
        subtitle="After-hours replay runs, metrics, and promotion proposals pending manual approval."
      />
      <div className="grid split">
        <Panel title="Latest Replay Runs">
          {runs.length === 0 ? (
            <EmptyState text="No lab runs yet." />
          ) : (
            <div className="tableWrap">
              <table>
                <thead>
                  <tr>
                    <th>Experiment</th>
                    <th>Strategy</th>
                    <th>Signals</th>
                    <th>Win Rate</th>
                    <th>Sharpe</th>
                    <th>Net</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  {runs.map((run) => (
                    <tr key={run.experiment_id}>
                      <td>{run.experiment_id}</td>
                      <td>{run.strategy_id}</td>
                      <td>{run.total_signals}</td>
                      <td>{pct(run.win_rate)}</td>
                      <td>{run.sharpe}</td>
                      <td className={signClass(run.net_pnl)}>{inr(run.net_pnl)}</td>
                      <td>
                        <span className={`badge ${run.promoted ? "ok" : "warn"}`}>{run.status}</span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </Panel>

        <Panel title="Promotion Proposals">
          {proposals.length === 0 ? (
            <EmptyState text="No promotion proposals available." />
          ) : (
            <ul className="list">
              {proposals.map((proposal) => (
                <li key={proposal.proposal_id} className="listItem">
                  <strong>{proposal.proposal_id}</strong>
                  <p>{proposal.summary}</p>
                  <p>
                    <strong>Risks:</strong> {proposal.risks}
                  </p>
                  <p>
                    <strong>Constraints:</strong> {proposal.recommended_constraints}
                  </p>
                  <span className="badge warn">{proposal.status}</span>
                </li>
              ))}
            </ul>
          )}
        </Panel>
      </div>
    </>
  );
}
