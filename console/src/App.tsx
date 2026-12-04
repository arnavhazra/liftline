import { useCallback, useEffect, useMemo, useState } from "react";
import { TOOLS, TOOL_LABEL, api, type Tool, type WorkspaceView } from "./api";
import { AlertsScreen } from "./screens/Alerts";
import { BriefScreen } from "./screens/Brief";
import { ExperimentsScreen } from "./screens/Experiments";
import { IdentityScreen } from "./screens/Identity";
import { IngestScreen } from "./screens/Ingest";
import { LedgerScreen } from "./screens/Ledger";
import { LoadDemoScreen } from "./screens/LoadDemo";
import { PacingScreen } from "./screens/Pacing";
import { ReconScreen } from "./screens/Recon";
import { ScenariosScreen } from "./screens/Scenarios";
import { WaterfallScreen } from "./screens/Waterfall";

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

  useEffect(() => {
    let cancelled = false;
    api
      .workspace()
      .then((workspace) => {
        if (!cancelled) setView(workspace);
      })
      .catch((err: unknown) => {
        if (!cancelled) setError(err instanceof Error ? err.message : String(err));
      });
    return () => {
      cancelled = true;
    };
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
        return <LoadDemoScreen view={view} busy={busy} onSeed={seed} onJump={setTool} />;
      case "ingest":
        return <IngestScreen view={view} onIngested={refresh} />;
      case "ledger":
        return <LedgerScreen view={view} />;
      case "identity":
        return <IdentityScreen view={view} />;
      case "waterfall":
        return <WaterfallScreen view={view} />;
      case "recon":
        return <ReconScreen view={view} />;
      case "experiments":
        return <ExperimentsScreen view={view} />;
      case "pacing":
        return <PacingScreen view={view} />;
      case "scenarios":
        return <ScenariosScreen view={view} onRan={refresh} />;
      case "alerts":
        return <AlertsScreen view={view} onJump={setTool} />;
      case "brief":
        return <BriefScreen view={view} />;
      default:
        return null;
    }
  }, [tool, view, busy, seed, refresh]);

  return (
    <div className="shell">
      <nav className="rail" aria-label="Tools">
        <div className="mark">
          Liftline
          <span>ops console</span>
        </div>
        {TOOLS.map((id) => (
          <button
            key={id}
            className={tool === id ? "active" : ""}
            onClick={() => setTool(id)}
            type="button"
          >
            {TOOL_LABEL[id]}
          </button>
        ))}
        <p className="status">{busy ? "working…" : view ? "Harbor demo workspace loaded" : "empty workspace"}</p>
      </nav>
      <main className="stage">
        {error ? <p className="err">{error}</p> : null}
        {screen}
      </main>
    </div>
  );
}
