export const TOOLS = [
  "load-demo",
  "ingest",
  "ledger",
  "identity",
  "waterfall",
  "recon",
  "experiments",
  "pacing",
  "scenarios",
  "alerts",
  "brief",
] as const;

export type Tool = (typeof TOOLS)[number];

export const TOOL_LABEL: Record<Tool, string> = {
  "load-demo": "Load demo",
  ingest: "Ingest",
  ledger: "Ledger",
  identity: "Identity",
  waterfall: "Waterfall",
  recon: "Recon",
  experiments: "Experiments",
  pacing: "Pacing",
  scenarios: "Scenarios",
  alerts: "Alerts",
  brief: "Brief",
};

const BASE = "";

async function req<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...(init?.headers ?? {}) },
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`${res.status} ${text}`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  health: () => req<{ status: string }>("/health"),
  seed: () => req<WorkspaceView>("/demo/seed", { method: "POST" }),
  workspace: () => req<WorkspaceView>("/workspace"),
  ingest: (channel: string, payload: unknown) =>
    req<{ accepted: number; quarantine: number }>("/ingest", {
      method: "POST",
      body: JSON.stringify({ channel, payload }),
    }),
  ledger: () => req<LedgerView>("/ledger"),
  identity: () => req<IdentityView>("/identity"),
  waterfall: (orderId?: string) =>
    req<WaterfallView>(orderId ? `/waterfall?order_id=${encodeURIComponent(orderId)}` : "/waterfall"),
  experiments: () => req<ExperimentsView>("/experiments"),
  pacing: () => req<{ campaigns: PacingRow[] }>("/pacing"),
  scenarios: () => req<ScenariosView>("/scenarios"),
  runScenario: (source: string, destination: string, fraction: number) =>
    req<{ requested: ScenarioRow }>("/scenarios", {
      method: "POST",
      body: JSON.stringify({ source, destination, fraction }),
    }),
  alerts: () => req<{ alerts: AlertRow[]; fatigue: FatigueCurve }>("/alerts"),
  recon: () => req<ReconView>("/recon"),
  brief: () => req<BriefView>("/brief"),
};

export type Rung = { name: string; minor: number; running_minor: number };
export type WaterfallItem = {
  order_id: string;
  channel: string;
  currency: string;
  net_minor: number;
  fees_minor?: number;
  captured_date?: string | null;
  rungs: Rung[];
};
export type WaterfallView = {
  net_payout_minor: number;
  by_channel: Record<string, number>;
  items: WaterfallItem[];
};
export type LedgerEvent = {
  event_id: string;
  event_type: string;
  source: string;
  external_id: string;
  ts: string;
  seq: number;
  content_hash: string;
  prev_hash: string;
};
export type LedgerView = {
  count: number;
  last_hash: string;
  by_type: Record<string, number>;
  by_source: Record<string, number>;
  events: LedgerEvent[];
};
export type Cluster = {
  cluster_id: string;
  members: string[];
  tokens: string[];
  orders: string[];
  evidence: { score: number; reasons: string[] }[];
};
export type IdentityView = { cluster_count: number; clusters: Cluster[] };
export type Lift = {
  lift: number;
  relative_lift: number;
  se: number;
  ci_low: number;
  ci_high: number;
  crosses_zero: boolean;
  treatment_mean: number;
  control_mean: number;
  method?: string;
  p_value?: number | null;
};
export type Placebo = { geo: string; att: number; pre_rmse: number };
export type SyntheticControl = {
  treated: string;
  donors: string[];
  weights: Record<string, number>;
  att: number;
  relative_att: number;
  pre_rmse: number;
  synthetic: number[];
  treated_series: number[];
  gap: number[];
  pre_end: number;
  placebos: Placebo[];
  p_value: number;
};
export type ExperimentDesign = {
  mde: number;
  geos_needed: number;
  n_treatment: number;
  n_control: number;
  target_att: number;
  powered: boolean;
};
export type ExperimentsView = {
  experiment: { experiment_id: string; name: string; state: string; history: string[]; design?: ExperimentDesign } | null;
  geo_lift: Lift | null;
  mean_diff?: Lift | null;
  synthetic_control: SyntheticControl | null;
  cuped: { theta: number; raw_mean: number; adjusted_mean: number; raw_var: number; adjusted_var: number } | null;
  did: { did: number; treatment_delta: number; control_delta: number } | null;
  treatment: number[];
  control: number[];
  geo_series?: Record<string, number[]>;
  synthetic?: number[];
  dates?: string[];
  pre_end?: number;
  injected_att?: number;
  design?: ExperimentDesign | null;
};
export type PacingRow = {
  campaign_id: string;
  channel: string;
  state: string;
  budget_minor: number;
  spent_minor: number;
  remaining_minor: number;
  day_index: number;
  even_pace_minor: number;
};
export type ScenarioRow = {
  name: string;
  mix: Record<string, number>;
  baseline_net_minor: number;
  scenario_net_minor: number;
  delta_net_minor: number;
  baseline_contribution_minor: number;
  scenario_contribution_minor: number;
  delta_contribution_minor: number;
  baseline_mer: number | null;
  scenario_mer: number | null;
  incremental_net_minor: number;
  icac: number | null;
  att: number;
};
export type ScenariosView = { greedy: { mix: Record<string, number> }; shift: ScenarioRow };
export type AlertRow = {
  alert_id: string;
  kind: string;
  severity: string;
  title: string;
  body: string;
  deep_link: string;
};
export type FatigueCurve = {
  frequencies: number[];
  ctrs: number[];
  change_index: number;
  pre_slope: number;
  post_slope: number;
};
export type BriefView = {
  markdown: string;
  net_payout_minor: number;
  ledger_count: number;
  last_hash: string;
};
export type ReconRow = {
  date: string;
  channel: string;
  spend_minor: number;
  gmv_minor: number;
  net_payout_minor: number;
  fees_minor: number;
  contribution_minor: number;
  mer: number | null;
  unexplained_minor: number;
};
export type ReconView = {
  rows: ReconRow[];
  totals: ReconRow;
  by_channel: Record<string, ReconRow>;
  gap_rows: ReconRow[];
  gap_threshold_minor: number;
};
export type WorkspaceView = {
  brand: string;
  channels: string[];
  days: number;
  seeded: boolean;
  ledger: LedgerView;
  waterfall: WaterfallView;
  experiments: ExperimentsView;
  pacing: PacingRow[];
  identity: Cluster[];
  alerts: AlertRow[];
  brief: BriefView;
  ingest: { quarantine: { reason: string; path: string; source: string }[] };
  scenarios: ScenariosView;
  recon?: ReconView;
  fatigue?: FatigueCurve;
};
