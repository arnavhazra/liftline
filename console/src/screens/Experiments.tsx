import type { WorkspaceView } from "../api";
import { formatLift } from "../format";

export function ExperimentsScreen({ view }: { view: WorkspaceView | null }) {
  const exp = view?.experiments;
  if (!view || !exp) return <p className="lede">Seed the demo first.</p>;
  const lift = exp.geo_lift ? formatLift(exp.geo_lift) : null;
  const max = Math.max(...(exp.treatment ?? [1]), ...(exp.control ?? [1]), 1);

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
              <th>Geo-lift</th>
              <td className={lift.decisive ? "tone-ok" : "tone-warn"}>
                {lift.point} (CI {lift.interval}) {lift.decisive ? "decisive" : "CI crosses zero"}
              </td>
            </tr>
            <tr>
              <th>Treatment / control</th>
              <td>
                {lift.treatment} / {lift.control}
              </td>
            </tr>
            <tr>
              <th>CUPED</th>
              <td>
                raw var {exp.cuped?.raw_var.toFixed(3)} → adj {exp.cuped?.adjusted_var.toFixed(3)} (θ{" "}
                {exp.cuped?.theta.toFixed(3)})
              </td>
            </tr>
            <tr>
              <th>DiD</th>
              <td>{exp.did?.did.toFixed(3)}</td>
            </tr>
          </tbody>
        </table>
      ) : null}
      <h1 style={{ marginTop: "1rem" }}>Daily series</h1>
      <div className="spark" aria-hidden="true">
        {(exp.treatment ?? []).map((v, i) => (
          <i key={`t-${i}`} style={{ height: `${(v / max) * 100}%`, background: "#6fbf8a" }} />
        ))}
      </div>
      <div className="spark" aria-hidden="true">
        {(exp.control ?? []).map((v, i) => (
          <i key={`c-${i}`} style={{ height: `${(v / max) * 100}%` }} />
        ))}
      </div>
    </section>
  );
}
