import { useMemo, useState } from "react";
import type { WorkspaceView } from "../api";
import { shortHash } from "../format";

export function LedgerScreen({ view }: { view: WorkspaceView | null }) {
  const [source, setSource] = useState("all");
  const events = useMemo(() => {
    const rows = view?.ledger.events ?? [];
    if (source === "all") return rows;
    return rows.filter((e) => e.source === source);
  }, [view, source]);

  if (!view) return <p className="lede">Seed the demo first.</p>;

  return (
    <section>
      <h1>Ledger</h1>
      <p className="lede">
        Append-only hash chain. {view.ledger.count} events. Head {shortHash(view.ledger.last_hash, 16)}.
      </p>
      <div className="row">
        <select value={source} onChange={(e) => setSource(e.target.value)}>
          <option value="all">all sources</option>
          {Object.keys(view.ledger.by_source).map((s) => (
            <option key={s} value={s}>
              {s}
            </option>
          ))}
        </select>
      </div>
      <table>
        <thead>
          <tr>
            <th>Seq</th>
            <th>Type</th>
            <th>Source</th>
            <th>External</th>
            <th>Hash</th>
            <th>Prev</th>
          </tr>
        </thead>
        <tbody>
          {events.map((e) => (
            <tr key={e.event_id}>
              <td>{e.seq}</td>
              <td>{e.event_type}</td>
              <td>{e.source}</td>
              <td>{e.external_id}</td>
              <td>{shortHash(e.content_hash)}</td>
              <td>{shortHash(e.prev_hash)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}
