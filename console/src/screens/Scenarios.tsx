import { useState } from "react";
import { api, type WorkspaceView } from "../api";
import { sgd } from "../format";

export function ScenariosScreen({
  view,
  onRan,
}: {
  view: WorkspaceView | null;
  onRan: () => void;
}) {
  const [fraction, setFraction] = useState(20);
  const [note, setNote] = useState<string | null>(null);
  const shift = view?.scenarios.shift;

  async function run() {
    const result = await api.runScenario("meta", "shopee", fraction / 100);
    setNote(
      `${result.requested.name}: Δ contribution ${sgd(result.requested.delta_contribution_minor)}, MER ${result.requested.scenario_mer?.toFixed(3) ?? "n/a"}`,
    );
    onRan();
  }

  if (!view) return <p className="lede">Seed the demo first.</p>;

  return (
    <section>
      <h1>Scenarios</h1>
      <p className="lede">
        Shift next-period spend Meta → Shopee and replay waterfall + synthetic-control ATT. Before/after is contribution and MER, not a fake lift.
      </p>
      <div className="row">
        <label>
          shift {fraction}% Meta → Shopee
          <input
            type="range"
            min={0}
            max={50}
            value={fraction}
            onChange={(e) => setFraction(Number(e.target.value))}
          />
        </label>
        <button className="act primary" type="button" onClick={() => void run()}>
          Evaluate mix
        </button>
        {note ? <span className="status">{note}</span> : null}
      </div>
      {shift ? (
        <table>
          <tbody>
            <tr>
              <th>Baseline net</th>
              <td>{sgd(shift.baseline_net_minor)}</td>
            </tr>
            <tr>
              <th>Scenario net</th>
              <td>{sgd(shift.scenario_net_minor)}</td>
            </tr>
            <tr>
              <th>Δ net</th>
              <td>{sgd(shift.delta_net_minor)}</td>
            </tr>
            <tr>
              <th>Baseline contribution</th>
              <td>{sgd(shift.baseline_contribution_minor)}</td>
            </tr>
            <tr>
              <th>Scenario contribution</th>
              <td>{sgd(shift.scenario_contribution_minor)}</td>
            </tr>
            <tr>
              <th>Baseline MER</th>
              <td>{shift.baseline_mer?.toFixed(3) ?? "n/a"}</td>
            </tr>
            <tr>
              <th>Scenario MER</th>
              <td>{shift.scenario_mer?.toFixed(3) ?? "n/a"}</td>
            </tr>
            <tr>
              <th>iCAC</th>
              <td>{shift.icac?.toFixed(3) ?? "n/a"}</td>
            </tr>
          </tbody>
        </table>
      ) : null}
    </section>
  );
}
