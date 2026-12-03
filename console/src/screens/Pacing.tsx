import type { WorkspaceView } from "../api";
import { pacingTone, sgd } from "../format";

export function PacingScreen({ view }: { view: WorkspaceView | null }) {
  const rows = view?.pacing ?? [];
  if (!view) return <p className="lede">Seed the demo first.</p>;

  return (
    <section>
      <h1>Pacing</h1>
      <p className="lede">
        Daily ticks versus the even-pace line. States: behind, on_track, overspend, exhausted,
        circuit_open.
      </p>
      <table>
        <thead>
          <tr>
            <th>Campaign</th>
            <th>Channel</th>
            <th>State</th>
            <th>Spent</th>
            <th>Budget</th>
            <th>Even-pace</th>
            <th>Day</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr key={row.campaign_id}>
              <td>{row.campaign_id}</td>
              <td>{row.channel}</td>
              <td className={`tone-${pacingTone(row.state)}`}>{row.state}</td>
              <td>{sgd(row.spent_minor)}</td>
              <td>{sgd(row.budget_minor)}</td>
              <td>{sgd(row.even_pace_minor)}</td>
              <td>{row.day_index}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}
