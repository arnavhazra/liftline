import { useMemo } from "react";
import type { ReconRow, WorkspaceView } from "../api";
import { reconCsv, sgd } from "../format";

function downloadCsv(rows: ReconRow[]) {
  const blob = new Blob([reconCsv(rows)], { type: "text/csv" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "harbor-recon.csv";
  a.click();
  URL.revokeObjectURL(url);
}

export function ReconScreen({ view }: { view: WorkspaceView | null }) {
  const recon = view?.recon;
  const rows = useMemo(() => recon?.rows ?? [], [recon]);
  if (!view || !recon) return <p className="lede">Seed the demo first.</p>;
  const tot = recon.totals;
  const gaps = new Set(recon.gap_rows.map((r) => `${r.date}:${r.channel}`));

  return (
    <section>
      <h1>Recon</h1>
      <p className="lede">
        Daily ads spend vs waterfall net payout vs captured GMV. Contribution is net minus spend; MER
        is net / spend; unexplained is GMV − net − known fees.
      </p>
      <div className="row">
        <span className="status">spend {sgd(tot.spend_minor)}</span>
        <span className="status">GMV {sgd(tot.gmv_minor)}</span>
        <span className="status">net {sgd(tot.net_payout_minor)}</span>
        <span className={tot.contribution_minor >= 0 ? "tone-ok" : "tone-bad"}>
          contribution {sgd(tot.contribution_minor)}
        </span>
        <span className="status">MER {tot.mer?.toFixed(3) ?? "n/a"}</span>
        <span className={tot.unexplained_minor === 0 ? "tone-ok" : "tone-warn"}>
          unexplained {sgd(tot.unexplained_minor)}
        </span>
        <button className="act" type="button" onClick={() => downloadCsv(rows)}>
          Download CSV
        </button>
      </div>
      <table>
        <thead>
          <tr>
            <th>Day</th>
            <th>Channel</th>
            <th>Spend</th>
            <th>GMV</th>
            <th>Net</th>
            <th>Fees</th>
            <th>Contribution</th>
            <th>MER</th>
            <th>Unexplained</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr
              key={`${row.date}:${row.channel}`}
              className={gaps.has(`${row.date}:${row.channel}`) ? "sel" : ""}
            >
              <td>{row.date}</td>
              <td>{row.channel}</td>
              <td>{sgd(row.spend_minor)}</td>
              <td>{sgd(row.gmv_minor)}</td>
              <td>{sgd(row.net_payout_minor)}</td>
              <td>{sgd(row.fees_minor)}</td>
              <td className={row.contribution_minor >= 0 ? "tone-ok" : "tone-bad"}>
                {sgd(row.contribution_minor)}
              </td>
              <td>{row.mer?.toFixed(3) ?? "—"}</td>
              <td className={row.unexplained_minor === 0 ? "" : "tone-warn"}>
                {sgd(row.unexplained_minor)}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}
