import type { WorkspaceView } from "../api";
import { sgd } from "../format";

export function LoadDemoScreen({
  view,
  busy,
  onSeed,
}: {
  view: WorkspaceView | null;
  busy: boolean;
  onSeed: () => void;
}) {
  return (
    <section>
      <h1>Load demo</h1>
      <p className="lede">
        Seed Harbor & Co — synthetic SEA D2C plus Shopee/Lazada, 45 days, four channels. No API keys.
        After seed, open Recon, then a payout on Waterfall, then Experiments for the synthetic-control overlay.
      </p>
      <div className="row">
        <button className="act primary" disabled={busy} onClick={onSeed} type="button">
          {busy ? "Seeding…" : "Seed Harbor & Co"}
        </button>
      </div>
      {view ? (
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
      ) : (
        <p className="lede">Workspace is empty until you seed.</p>
      )}
    </section>
  );
}
