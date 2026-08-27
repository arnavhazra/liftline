import { useMemo, useState } from "react";
import type { WorkspaceView } from "../api";
import { formatRungs, sgd, waterfallHeadline } from "../format";

export function WaterfallScreen({ view }: { view: WorkspaceView | null }) {
  const items = useMemo(() => view?.waterfall.items ?? [], [view]);
  const [id, setId] = useState<string | null>(null);
  const selected = useMemo(
    () => items.find((i) => i.order_id === id) ?? items[0],
    [items, id],
  );

  if (!view) return <p className="lede">Seed the demo first.</p>;

  return (
    <section>
      <h1>Waterfall</h1>
      <p className="lede">
        Workspace net {sgd(view.waterfall.net_payout_minor)}. Click a payout to inspect every fee
        rung. Gross → commission → shipping → voucher → payment fee → withholding → net.
      </p>
      <div className="row">
        {Object.entries(view.waterfall.by_channel).map(([ch, minor]) => (
          <span key={ch} className="status">
            {ch} {sgd(minor)}
          </span>
        ))}
      </div>
      <table>
        <thead>
          <tr>
            <th>Payout</th>
            <th>Channel</th>
            <th>Net</th>
          </tr>
        </thead>
        <tbody>
          {items.slice(0, 40).map((item) => (
            <tr
              key={item.order_id}
              className={item.order_id === selected?.order_id ? "sel" : ""}
              onClick={() => setId(item.order_id)}
            >
              <td>{item.order_id}</td>
              <td>{item.channel}</td>
              <td>{sgd(item.net_minor)}</td>
            </tr>
          ))}
        </tbody>
      </table>
      {selected ? (
        <>
          <h1 style={{ marginTop: "1rem" }}>{waterfallHeadline(selected)}</h1>
          <div className="cascade">
            {formatRungs(selected.rungs).map((rung) => (
              <div className={`rung ${rung.kind}`} key={rung.name}>
                <span>{rung.name}</span>
                <span>{rung.amount}</span>
                <span>{rung.running}</span>
              </div>
            ))}
          </div>
        </>
      ) : null}
    </section>
  );
}
