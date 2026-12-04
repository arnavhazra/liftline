import type { Tool, WorkspaceView } from "../api";
import { sgd } from "../format";

const JUMPS: { tool: Tool; label: string }[] = [
  { tool: "waterfall", label: "Waterfall (Net Payout)" },
  { tool: "recon", label: "Recon (Daily GMV vs Settlement)" },
  { tool: "experiments", label: "Experiments (Synthetic-Control Geo-Lift + CUPED)" },
  { tool: "pacing", label: "Pacing" },
  { tool: "scenarios", label: "Scenarios (Budget Allocator)" },
  { tool: "brief", label: "Analyst Brief" },
];

export function LoadDemoScreen({
  view,
  busy,
  onSeed,
  onJump,
}: {
  view: WorkspaceView | null;
  busy: boolean;
  onSeed: () => void;
  onJump: (tool: Tool) => void;
}) {
  return (
    <section>
      <h1>Load demo</h1>
      <p className="lede">
        Demo mode uses a deterministic Harbor & Co workspace: SEA direct commerce plus Shopee and Lazada, 45 days, four channels. No API keys.
        After seed, open Recon, then a payout on Waterfall, then Experiments for the synthetic-control overlay.
      </p>
      <div className="row">
        <button className="act primary" disabled={busy} onClick={onSeed} type="button">
          {busy ? "Seeding…" : "Seed Harbor & Co"}
        </button>
      </div>
      {view ? (
        <>
          <div className="jumps">
            {JUMPS.map((jump) => (
              <button key={jump.tool} type="button" onClick={() => onJump(jump.tool)}>
                {jump.label}
              </button>
            ))}
          </div>
          <table>
          <tbody>
            <tr>
              <th>Brand</th>
              <td>{view.brand}</td>
            </tr>
            <tr>
              <th>Channels</th>
              <td>{view.channels.join(" · ")}</td>
            </tr>
            <tr>
              <th>Days</th>
              <td>{view.days}</td>
            </tr>
            <tr>
              <th>Ledger</th>
              <td>{view.ledger.count} events</td>
            </tr>
            <tr>
              <th>Net payout</th>
              <td>{sgd(view.waterfall.net_payout_minor)}</td>
            </tr>
          </tbody>
        </table>
        </>
      ) : (
        <p className="lede">{busy ? "Loading Harbor & Co…" : "Workspace is empty until you seed."}</p>
      )}
    </section>
  );
}
