import { useState } from "react";
import { api, type WorkspaceView } from "../api";

const SAMPLE = `{
  "data": [
    {
      "campaign_id": "manual",
      "date_start": "2026-07-28",
      "spend": "12.00",
      "actions": [{"action_type": "purchase", "value": "1"}],
      "action_values": [{"action_type": "purchase", "value": "40.00"}]
    }
  ]
}`;

export function IngestScreen({
  view,
  onIngested,
}: {
  view: WorkspaceView | null;
  onIngested: () => void;
}) {
  const [channel, setChannel] = useState("meta");
  const [text, setText] = useState(SAMPLE);
  const [msg, setMsg] = useState<string | null>(null);

  async function send() {
    const payload = JSON.parse(text) as unknown;
    const result = await api.ingest(channel, payload);
    setMsg(`accepted ${result.accepted}, quarantine ${result.quarantine}`);
    onIngested();
  }

  async function onFile(file: File) {
    const raw = await file.text();
    setText(raw);
    const payload = JSON.parse(raw) as unknown;
    const result = await api.ingest(channel, payload);
    setMsg(`${file.name}: accepted ${result.accepted}, quarantine ${result.quarantine}`);
    onIngested();
  }

  return (
    <section>
      <h1>Ingest</h1>
      <p className="lede">Drop a channel dump (JSON) or paste. Invalid rows land in quarantine with a reason.</p>
      <div className="row">
        <select value={channel} onChange={(e) => setChannel(e.target.value)}>
          <option value="meta">meta</option>
          <option value="shopify">shopify</option>
          <option value="shopee">shopee</option>
          <option value="lazada">lazada</option>
        </select>
        <label className="file">
          Choose dump
          <input
            type="file"
            accept="application/json,.json,.csv,text/csv"
            hidden
            onChange={(e) => {
              const file = e.target.files?.[0];
              if (file) void onFile(file);
            }}
          />
        </label>
        <button className="act primary" type="button" onClick={() => void send()}>
          Parse into ledger
        </button>
        {msg ? <span className="status">{msg}</span> : null}
      </div>
      <textarea value={text} onChange={(e) => setText(e.target.value)} />
      <h1 style={{ marginTop: "1.2rem" }}>Quarantine</h1>
      <table>
        <thead>
          <tr>
            <th>Source</th>
            <th>Reason</th>
            <th>Path</th>
          </tr>
        </thead>
        <tbody>
          {(view?.ingest.quarantine ?? []).map((row, i) => (
            <tr key={`${row.path}-${i}`}>
              <td>{row.source}</td>
              <td>{row.reason}</td>
              <td>{row.path}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}
