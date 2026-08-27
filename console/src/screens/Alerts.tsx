import type { Tool, WorkspaceView } from "../api";

const LINK: Record<string, Tool> = {
  "/waterfall": "waterfall",
  "/pacing": "pacing",
  "/experiments": "experiments",
  "/identity": "identity",
  "/ledger": "ledger",
  "/alerts": "alerts",
};

export function AlertsScreen({
  view,
  onJump,
}: {
  view: WorkspaceView | null;
  onJump: (tool: Tool) => void;
}) {
  if (!view) return <p className="lede">Seed the demo first.</p>;

  return (
    <section>
      <h1>Alerts</h1>
      <p className="lede">Deterministic inbox. Deep-link into ledger, waterfall, or experiments.</p>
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
    </section>
  );
}
