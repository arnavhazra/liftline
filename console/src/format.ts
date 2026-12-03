import type { Lift, ReconRow, Rung, WaterfallItem } from "./api";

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

function csvCell(value: string | number | null | undefined): string {
  const text = value == null ? "" : String(value);
  if (/[",\n]/.test(text)) return `"${text.replaceAll('"', '""')}"`;
  return text;
}

export function waterfallCsv(items: WaterfallItem[]): string {
  const header = ["order_id", "channel", "net_minor", "fees_minor", "captured_date"];
  const lines = [header.join(",")];
  for (const item of items) {
    lines.push(
      [
        csvCell(item.order_id),
        csvCell(item.channel),
        item.net_minor,
        item.fees_minor ?? "",
        csvCell(item.captured_date ?? ""),
      ].join(","),
    );
  }
  return lines.join("\n") + "\n";
}

export function reconCsv(rows: ReconRow[]): string {
  const header = [
    "date",
    "channel",
    "spend_minor",
    "gmv_minor",
    "net_payout_minor",
    "fees_minor",
    "contribution_minor",
    "mer",
    "unexplained_minor",
  ];
  const lines = [header.join(",")];
  for (const row of rows) {
    lines.push(
      [
        row.date,
        row.channel,
        row.spend_minor,
        row.gmv_minor,
        row.net_payout_minor,
        row.fees_minor,
        row.contribution_minor,
        row.mer ?? "",
        row.unexplained_minor,
      ].join(","),
    );
  }
  return lines.join("\n") + "\n";
}
