import { useState } from "react";
import type { WorkspaceView } from "../api";

export function IdentityScreen({ view }: { view: WorkspaceView | null }) {
  const clusters = view?.identity ?? [];
  const [open, setOpen] = useState<string | null>(clusters[0]?.cluster_id ?? null);
  const selected = clusters.find((c) => c.cluster_id === open);

  if (!view) return <p className="lede">Seed the demo first.</p>;

  return (
    <section>
      <h1>Identity</h1>
      <p className="lede">
        Hashed tokens only. {clusters.length} clusters. Click a cluster for merge evidence.
      </p>
      <table>
        <thead>
          <tr>
            <th>Cluster</th>
            <th>Members</th>
            <th>Orders</th>
            <th>Tokens</th>
          </tr>
        </thead>
        <tbody>
          {clusters.map((c) => (
            <tr key={c.cluster_id} className={c.cluster_id === open ? "sel" : ""} onClick={() => setOpen(c.cluster_id)}>
              <td>{c.cluster_id}</td>
              <td>{c.members.length}</td>
              <td>{c.orders.length}</td>
              <td>{c.tokens.length}</td>
            </tr>
          ))}
        </tbody>
      </table>
      {selected ? (
        <>
          <h1 style={{ marginTop: "1rem" }}>Why it linked</h1>
          <p className="lede">{selected.members.join(" · ")}</p>
          <table>
            <thead>
              <tr>
                <th>Score</th>
                <th>Reasons</th>
              </tr>
            </thead>
            <tbody>
              {selected.evidence.slice(0, 8).map((e, i) => (
                <tr key={i}>
                  <td>{e.score}</td>
                  <td>{e.reasons.join(", ")}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </>
      ) : null}
    </section>
  );
}
