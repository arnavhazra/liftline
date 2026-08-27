import { useCallback, useMemo, useState } from "react";
import { api, type Tool, type WorkspaceView } from "./api";
import { IngestScreen } from "./screens/Ingest";
import { LedgerScreen } from "./screens/Ledger";
import { LoadDemoScreen } from "./screens/LoadDemo";
import { WaterfallScreen } from "./screens/Waterfall";

const PARTIAL: Tool[] = ["load-demo", "ingest", "ledger", "waterfall"];

const LABEL: Record<string, string> = {
  "load-demo": "Load demo",
  ingest: "Ingest",
  ledger: "Ledger",
  waterfall: "Waterfall",
};

export default function App() {
  const [tool, setTool] = useState<Tool>("load-demo");
  const [view, setView] = useState<WorkspaceView | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    setBusy(true);
    setError(null);
    try {
      setView(await api.workspace());
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setBusy(false);
    }
  }, []);

  const seed = useCallback(async () => {
    setBusy(true);
    setError(null);
    try {
      setView(await api.seed());
      setTool("waterfall");
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setBusy(false);
    }
  }, []);

  const screen = useMemo(() => {
    switch (tool) {
      case "load-demo":
        return <LoadDemoScreen view={view} busy={busy} onSeed={seed} />;
      case "ingest":
        return <IngestScreen view={view} onIngested={refresh} />;
      case "ledger":
        return <LedgerScreen view={view} />;
      case "waterfall":
        return <WaterfallScreen view={view} />;
      default:
        return <p className="lede">This tool lands in the next slice.</p>;
    }
  }, [tool, view, busy, seed, refresh]);

  return (
    <div className="shell">
      <nav className="rail" aria-label="Tools">
        <div className="mark">
          Liftline
          <span>ops console</span>
        </div>
        {PARTIAL.map((id) => (
          <button
            key={id}
            className={tool === id ? "active" : ""}
            onClick={() => setTool(id)}
            type="button"
          >
            {LABEL[id]}
          </button>
        ))}
        <p className="status">{busy ? "working…" : view ? "harbor seeded" : "empty workspace"}</p>
      </nav>
      <main className="stage">
        {error ? <p className="err">{error}</p> : null}
        {screen}
      </main>
    </div>
  );
}
