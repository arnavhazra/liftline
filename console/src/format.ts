import type { Lift, Rung, WaterfallItem } from "./api";

export function sgd(minor: number): string {
  const sign = minor < 0 ? "-" : "";
  return `${sign}SGD ${(Math.abs(minor) / 100).toLocaleString("en-SG", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })}`;
}

export function shortHash(hash: string, n = 10): string {
  return hash.slice(0, n);
}

export type RungView = {
  name: string;
  amount: string;
  running: string;
  kind: "gross" | "fee" | "net";
};

export function formatRungs(rungs: Rung[]): RungView[] {
  return rungs.map((rung) => ({
    name: rung.name.replaceAll("_", " "),
    amount: sgd(rung.minor),
    running: sgd(rung.running_minor),
    kind: rung.name === "gross" ? "gross" : rung.name === "net_payout" ? "net" : "fee",
  }));
}

export function waterfallHeadline(item: WaterfallItem): string {
  return `${item.channel} ${item.order_id} → ${sgd(item.net_minor)}`;
}

export type LiftView = {
  point: string;
  interval: string;
  decisive: boolean;
  treatment: string;
  control: string;
};

export function formatLift(lift: Lift): LiftView {
  return {
    point: lift.lift.toFixed(3),
    interval: `${lift.ci_low.toFixed(3)} … ${lift.ci_high.toFixed(3)}`,
    decisive: !lift.crosses_zero,
    treatment: lift.treatment_mean.toFixed(2),
    control: lift.control_mean.toFixed(2),
  };
}

export function pacingTone(state: string): "ok" | "warn" | "bad" | "off" {
  if (state === "on_track") return "ok";
  if (state === "behind") return "warn";
  if (state === "overspend" || state === "exhausted") return "bad";
  return "off";
}
