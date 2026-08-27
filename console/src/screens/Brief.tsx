import type { WorkspaceView } from "../api";

export function BriefScreen({ view }: { view: WorkspaceView | null }) {
  const md = view?.brief.markdown;
  if (!view || !md) return <p className="lede">Seed the demo first.</p>;

  function download() {
    const blob = new Blob([md ?? ""], { type: "text/markdown" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "harbor-brief.md";
    a.click();
    URL.revokeObjectURL(url);
  }

  return (
    <section>
      <h1>Analyst brief</h1>
      <p className="lede">Deterministic Markdown from ledger + waterfall + lift + pacing + alerts. No LLM.</p>
      <div className="row">
        <button className="act primary" type="button" onClick={download}>
          Download
        </button>
      </div>
      <pre className="brief">{md}</pre>
    </section>
  );
}
