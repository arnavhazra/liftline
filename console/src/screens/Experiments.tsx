import type { WorkspaceView } from "../api";
import { formatLift } from "../format";

function OverlayChart({
  treated,
  synthetic,
  preEnd,
}: {
  treated: number[];
  synthetic: number[];
  preEnd: number;
}) {
  const w = 720;
  const h = 200;
  const pad = 28;
  const n = Math.max(treated.length, 2);
  const values = [...treated, ...synthetic];
  const lo = Math.min(...values);
  const hi = Math.max(...values, lo + 1);
  const sx = (i: number) => pad + (i / (n - 1)) * (w - 2 * pad);
  const sy = (v: number) => h - pad - ((v - lo) / (hi - lo)) * (h - 2 * pad);
  const path = (series: number[]) =>
    series.map((v, i) => `${i === 0 ? "M" : "L"}${sx(i).toFixed(1)},${sy(v).toFixed(1)}`).join(" ");
  const cut = sx(Math.min(preEnd, n - 1));

  return (
    <svg className="chart" viewBox={`0 0 ${w} ${h}`} role="img" aria-label="Treated vs synthetic control">
      <line x1={cut} x2={cut} y1={pad} y2={h - pad} className="chart-cut" />
      <path d={path(synthetic)} className="chart-synth" fill="none" />
      <path d={path(treated)} className="chart-treat" fill="none" />
      <text x={pad} y={14} className="chart-label">
        treated
      </text>
      <text x={pad + 70} y={14} className="chart-label synth">
        synthetic
      </text>
      <text x={cut + 6} y={14} className="chart-label">
        treatment start
      </text>
    </svg>
  );
}

function PlaceboBars({ atts, treatedAtt }: { atts: number[]; treatedAtt: number }) {
  const w = 720;
  const h = 120;
  const pad = 24;
  const all = [...atts, treatedAtt];
  const mag = Math.max(...all.map((a) => Math.abs(a)), 1);
  const barW = Math.max(8, (w - 2 * pad) / Math.max(all.length, 1) - 6);
  return (
    <svg className="chart" viewBox={`0 0 ${w} ${h}`} role="img" aria-label="In-space placebo ATTs">
      <line x1={pad} x2={w - pad} y1={h / 2} y2={h / 2} className="chart-cut" />
      {atts.map((att, i) => {
        const x = pad + i * ((w - 2 * pad) / Math.max(atts.length + 1, 1));
        const mid = h / 2;
        const height = (Math.abs(att) / mag) * (h / 2 - 8);
        const y = att >= 0 ? mid - height : mid;
        return <rect key={i} x={x} y={y} width={barW} height={height} className="chart-placebo" />;
      })}
      <rect
        x={w - pad - barW}
        y={treatedAtt >= 0 ? h / 2 - (Math.abs(treatedAtt) / mag) * (h / 2 - 8) : h / 2}
        width={barW}
        height={(Math.abs(treatedAtt) / mag) * (h / 2 - 8)}
        className="chart-treat-fill"
      />
    </svg>
  );
}

export function ExperimentsScreen({ view }: { view: WorkspaceView | null }) {
  const exp = view?.experiments;
  if (!view || !exp) return <p className="lede">Seed the demo first.</p>;
  const lift = exp.geo_lift ? formatLift(exp.geo_lift) : null;
  const sc = exp.synthetic_control;
  const treated = sc?.treated_series ?? exp.treatment ?? [];
  const synthetic = sc?.synthetic ?? exp.synthetic ?? [];
  const preEnd = sc?.pre_end ?? exp.pre_end ?? 15;
  const design = exp.design ?? exp.experiment?.design;
  const weights = Object.entries(sc?.weights ?? {}).sort((a, b) => b[1] - a[1]);

  return (
    <section>
      <h1>Experiments</h1>
      <p className="lede">
        {exp.experiment?.name} · state `{exp.experiment?.state}` · history{" "}
        {exp.experiment?.history.join(" → ")}
      </p>
      {lift ? (
        <table>
          <tbody>
            <tr>
              <th>Synthetic-control ATT</th>
              <td className={lift.decisive ? "tone-ok" : "tone-warn"}>
                {lift.point} (CI {lift.interval}) {lift.decisive ? "decisive" : "placebo p not extreme"}
                {exp.geo_lift?.p_value != null ? ` · p=${exp.geo_lift.p_value.toFixed(3)}` : ""}
              </td>
            </tr>
            <tr>
              <th>Treated / synthetic post</th>
              <td>
                {lift.treatment} / {lift.control}
              </td>
            </tr>
            <tr>
              <th>Pre-fit RMSE</th>
              <td>{sc?.pre_rmse.toFixed(3) ?? "n/a"}</td>
            </tr>
            <tr>
              <th>MDE / geos needed</th>
              <td>
                {design
                  ? `${design.mde.toFixed(3)} · ${design.geos_needed} geos/arm · ${design.powered ? "powered" : "underpowered"}`
                  : "n/a"}
              </td>
            </tr>
            <tr>
              <th>CUPED (diagnostic)</th>
              <td>
                raw var {exp.cuped?.raw_var.toFixed(3)} → adj {exp.cuped?.adjusted_var.toFixed(3)} (θ{" "}
                {exp.cuped?.theta.toFixed(3)})
              </td>
            </tr>
            <tr>
              <th>DiD (diagnostic)</th>
              <td>{exp.did?.did.toFixed(3)}</td>
            </tr>
          </tbody>
        </table>
      ) : null}
      <h1 style={{ marginTop: "1rem" }}>Treated vs synthetic</h1>
      {treated.length ? <OverlayChart treated={treated} synthetic={synthetic} preEnd={preEnd} /> : null}
      <h1 style={{ marginTop: "1rem" }}>Donor weights</h1>
      <table>
        <thead>
          <tr>
            <th>Geo</th>
            <th>Weight</th>
          </tr>
        </thead>
        <tbody>
          {weights.map(([geo, w]) => (
            <tr key={geo}>
              <td>{geo}</td>
              <td>{w.toFixed(4)}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <h1 style={{ marginTop: "1rem" }}>In-space placebos</h1>
      <PlaceboBars atts={(sc?.placebos ?? []).map((p) => p.att)} treatedAtt={sc?.att ?? 0} />
    </section>
  );
}
