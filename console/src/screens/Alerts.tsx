import type { FatigueCurve, Tool, WorkspaceView } from "../api";

const LINK: Record<string, Tool> = {
  "/waterfall": "waterfall",
  "/recon": "recon",
  "/pacing": "pacing",
  "/experiments": "experiments",
  "/identity": "identity",
  "/ledger": "ledger",
  "/alerts": "alerts",
};

function FatigueChart({ curve }: { curve: FatigueCurve }) {
  const w = 640;
  const h = 180;
  const pad = 28;
  const xs = curve.frequencies;
  const ys = curve.ctrs;
  if (xs.length < 2) return null;
  const minX = Math.min(...xs);
  const maxX = Math.max(...xs);
  const minY = Math.min(...ys);
  const maxY = Math.max(...ys, minY + 0.001);
  const sx = (x: number) => pad + ((x - minX) / (maxX - minX || 1)) * (w - 2 * pad);
  const sy = (y: number) => h - pad - ((y - minY) / (maxY - minY || 1)) * (h - 2 * pad);
  const d = ys
    .map((y, i) => `${i === 0 ? "M" : "L"}${sx(xs[i]).toFixed(1)},${sy(y).toFixed(1)}`)
    .join(" ");
  const cutX = sx(xs[Math.min(curve.change_index, xs.length - 1)]);
  return (
    <svg className="chart" viewBox={`0 0 ${w} ${h}`} role="img" aria-label="Frequency vs CTR fatigue">
      <line x1={cutX} x2={cutX} y1={pad} y2={h - pad} className="chart-cut" />
      <path d={d} className="chart-treat" fill="none" />
      {xs.map((x, i) => (
        <circle key={i} cx={sx(x)} cy={sy(ys[i])} r={2.4} className="chart-treat-fill" />
      ))}
      <text x={cutX + 6} y={16} className="chart-label">
        change-point
      </text>
    </svg>
  );
}

export function AlertsScreen({
  view,
  onJump,
}: {
  view: WorkspaceView | null;
  onJump: (tool: Tool) => void;
}) {
  if (!view) return <p className="lede">Seed the demo first.</p>;
  const curve = view.fatigue;

  return (
    <section>
      <h1>Alerts</h1>
      <p className="lede">Deterministic inbox. Deep-link into recon, ledger, waterfall, or experiments.</p>
      <table>
        <thead>
          <tr>
            <th>Sev</th>
            <th>Kind</th>
            <th>Title</th>
            <th>Link</th>
          </tr>
        </thead>
        <tbody>
          {view.alerts.map((a) => (
            <tr key={a.alert_id}>
              <td>{a.severity}</td>
              <td>{a.kind}</td>
              <td>
                <strong>{a.title}</strong>
                <div className="lede">{a.body}</div>
              </td>
              <td>
                <button
                  className="act"
                  type="button"
                  onClick={() => onJump(LINK[a.deep_link] ?? "alerts")}
                >
                  open
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      {curve ? (
        <>
          <h1 style={{ marginTop: "1rem" }}>Creative fatigue</h1>
          <p className="lede">
            Frequency vs CTR. Change-point at index {curve.change_index} (pre slope{" "}
            {curve.pre_slope.toFixed(4)} → post {curve.post_slope.toFixed(4)}).
          </p>
          <FatigueChart curve={curve} />
        </>
      ) : null}
    </section>
  );
}
