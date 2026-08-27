"""Harbor & Co demo workspace: 45 days of synthetic SEA commerce + ads."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Any

from liftline.alerts import collect_alerts
from liftline.allocator import (
    ChannelPoint,
    Constraints,
    evaluate_scenario,
    greedy_allocate,
    shift_mix,
)
from liftline.allocator.greedy import Allocation
from liftline.brief import BriefInputs, render_json
from liftline.fatigue import fatigue_alert, fit_change_point
from liftline.identity import IdentityGraph
from liftline.incrementality import (
    Experiment,
    cuped,
    estimate_did,
    estimate_geo_lift,
    holdout_design,
    synthetic_control_lift,
)
from liftline.ledger import LedgerStore
from liftline.pacing import BudgetPlan, PacingMachine, apply_tick
from liftline.parsers import parse_lazada, parse_meta, parse_shopee, parse_shopify
from liftline.recon import reconcile
from liftline.settlement import settle_orders
from liftline.settlement.waterfall import payout_events
from liftline.types import EventType, ExperimentState

START = date(2026, 6, 13)
DAYS = 45
WORKSPACE = "harbor"
HARBOR_GEOS = ("SG", "MY", "TH", "ID", "VN")
HARBOR_TREATED = "SG"
HARBOR_DONORS = ("MY", "TH", "ID", "VN")
HARBOR_PRE_END = 15
HARBOR_INJECTED_ATT = 9.0
RECON_WEEK_START = START
RECON_WEEK_END = START + timedelta(days=6)
_GEO_LEVEL = {"SG": 0.0, "MY": -0.6, "TH": 0.9, "ID": -1.2, "VN": 0.5}
_GEO_SEASON = {"SG": 1.0, "MY": 0.92, "TH": 1.04, "ID": 0.96, "VN": 1.01}
TOKEN_A = "sha256:" + hashlib.sha256(b"harbor-buyer-a").hexdigest()
TOKEN_B = "sha256:" + hashlib.sha256(b"harbor-buyer-b").hexdigest()
TOKEN_C = "sha256:" + hashlib.sha256(b"harbor-buyer-c").hexdigest()


def _iso(d: date) -> str:
    return d.isoformat()


def _ts(d: date, hour: int = 8) -> str:
    return f"{d.isoformat()}T{hour:02d}:00:00Z"


def _token(tag: str) -> str:
    return "sha256:" + hashlib.sha256(tag.encode()).hexdigest()


def harbor_geo_series(days: int = DAYS) -> dict[str, list[float]]:
    """Daily treated + donor series. Injected ATT lands on SG after the pre-period.

    Inspectable copy: fixtures/brands/sea-demo/geos.json. Tests assert generation matches.
    """
    series: dict[str, list[float]] = {geo: [] for geo in HARBOR_GEOS}
    for i in range(days):
        base = 42.0 + (i % 5) * 0.4
        for geo in HARBOR_GEOS:
            season = ((i % 7) - 3) * 0.18 * _GEO_SEASON[geo]
            rank = HARBOR_GEOS.index(geo)
            noise = ((i * (rank + 3) + rank * 5) % 7 - 3) * 0.12
            att = HARBOR_INJECTED_ATT if geo == HARBOR_TREATED and i >= HARBOR_PRE_END else 0.0
            series[geo].append(round(base + _GEO_LEVEL[geo] + season + noise + att, 6))
    return series


@dataclass
class Workspace:
    store: LedgerStore
    identity: IdentityGraph = field(default_factory=IdentityGraph)
    quarantine: list[dict[str, Any]] = field(default_factory=list)
    orders: list[dict[str, Any]] = field(default_factory=list)
    machines: list[PacingMachine] = field(default_factory=list)
    experiment: Experiment | None = None
    geo_series: dict[str, list[float]] = field(default_factory=dict)
    treatment: list[float] = field(default_factory=list)
    control: list[float] = field(default_factory=list)
    pre_t: list[float] = field(default_factory=list)
    post_t: list[float] = field(default_factory=list)
    pre_c: list[float] = field(default_factory=list)
    post_c: list[float] = field(default_factory=list)
    covariate: list[float] = field(default_factory=list)
    spend_by_channel: dict[str, int] = field(default_factory=dict)
    spend_days: list[dict[str, Any]] = field(default_factory=list)
    seeded: bool = False

    def ingest(self, channel: str, payload: Any) -> dict[str, Any]:
        parsers = {
            "meta": parse_meta,
            "shopify": parse_shopify,
            "shopee": parse_shopee,
            "lazada": parse_lazada,
        }
        if channel not in parsers:
            raise ValueError(f"unknown channel {channel}")
        parsed = parsers[channel](payload)
        accepted = 0
        for row in parsed.accepted:
            self._commit_row(channel, row)
            accepted += 1
        for q in parsed.quarantine:
            self.quarantine.append(
                {"source": q.source, "reason": q.reason, "path": q.path, "state": q.state}
            )
        return {
            "accepted": accepted,
            "quarantine": len(parsed.quarantine),
            "next_cursor": parsed.next_cursor,
            "states": parsed.states_visited,
        }

    def _commit_row(self, channel: str, row: dict[str, Any]) -> None:
        if channel == "meta":
            self.store.append(
                EventType.SPEND_POSTED,
                "meta",
                row["external_id"],
                row,
                _ts(date.fromisoformat(row["date"])),
            )
            self.spend_by_channel["meta"] = self.spend_by_channel.get("meta", 0) + int(row["spend_minor"])
            self.spend_days.append(
                {"date": row["date"], "channel": "meta", "spend_minor": int(row["spend_minor"])}
            )
            return
        captured = (
            str(row.get("created_at") or row.get("order_date") or row.get("payout_date") or "")[:10]
            or _iso(START)
        )
        order = {
            "order_id": row["external_id"],
            "channel": channel,
            "gross_minor": int(row.get("gross_minor") or row.get("escrow_minor") or 0),
            "currency": row.get("currency") or "SGD",
            "platform_commission_minor": row.get("commission_minor") or row.get("platform_commission_minor"),
            "shipping_minor": row.get("shipping_minor"),
            "voucher_minor": row.get("voucher_minor"),
            "payment_fee_minor": row.get("payment_fee_minor"),
            "withholding_minor": row.get("withholding_minor"),
            "geo": row.get("geo") or "SG",
            "captured_date": captured,
        }
        self.orders.append(order)
        self.store.append(EventType.ORDER_CAPTURED, channel, row["external_id"], row, row.get("created_at") or row.get("payout_date") or _ts(START))
        tokens = [row.get("email_hash") or row.get("buyer_hash") or row.get("phone_hash")]
        self.identity.observe(source=channel, external_id=row["external_id"], tokens=tokens, geo=order["geo"])

    def settle(self):
        book = settle_orders(self.orders)
        for event in payout_events(book, _ts(START + timedelta(days=DAYS))):
            self.store.append(
                EventType(event["event_type"]),
                event["source"],
                event["external_id"],
                event["payload"],
                event["ts"],
            )
        recon = reconcile(spend=self.spend_days, orders=self.orders, book=book)
        for row in recon.gap_rows():
            self.store.append(
                EventType.RECON_GAP,
                row.channel,
                f"{row.date}:{row.channel}",
                row.as_dict(),
                _ts(date.fromisoformat(row.date), 23),
            )
        return book


def build_meta_day(day: date, campaign: str, ad: str, spend: float, freq: float, ctr: float) -> dict[str, Any]:
    impressions = 8000 + (day.toordinal() % 17) * 120
    clicks = int(impressions * ctr)
    purchases = max(1, clicks // 45)
    return {
        "campaign_id": campaign,
        "ad_id": ad,
        "date_start": _iso(day),
        "spend": f"{spend:.2f}",
        "impressions": str(impressions),
        "clicks": str(clicks),
        "reach": str(int(impressions / max(freq, 1))),
        "frequency": f"{freq:.2f}",
        "actions": [{"action_type": "purchase", "value": str(purchases)}],
        "action_values": [{"action_type": "purchase", "value": f"{purchases * 42:.2f}"}],
    }


def seed_harbor(store: LedgerStore | None = None) -> Workspace:
    ws = Workspace(store=store or LedgerStore(workspace_id=WORKSPACE))
    meta_rows: list[dict[str, Any]] = []
    shopify_edges: list[dict[str, Any]] = []
    shopee_rows: list[dict[str, Any]] = []
    lazada_rows: list[dict[str, Any]] = []
    covariate: list[float] = []
    geo_series = harbor_geo_series()

    plan_meta = BudgetPlan("c-prospect", "meta", DAYS, 180_000)
    plan_retarget = BudgetPlan("c-retarget", "meta", DAYS, 90_000)
    m1, m2 = PacingMachine(plan_meta), PacingMachine(plan_retarget)

    for i in range(DAYS):
        day = START + timedelta(days=i)
        cov = 38.0 + (i % 7) * 0.3
        covariate.append(cov)
        spend_p = 38.0 + (i % 6) * 1.4
        spend_r = 18.0 + (i % 5) * 0.9
        freq = 1.2 + i * 0.08
        ctr = max(0.008, 0.042 - i * 0.0007)
        meta_rows.append(build_meta_day(day, "c-prospect", "ad-prospect", spend_p, freq, ctr))
        meta_rows.append(build_meta_day(day, "c-retarget", "ad-retarget", spend_r, freq * 0.9, ctr * 1.1))
        apply_tick(m1, int(round(spend_p * 100)))
        apply_tick(m2, int(round(spend_r * 100)))
        ws.store.append(
            EventType.PACING_TICK,
            "meta",
            f"c-prospect:{_iso(day)}",
            m1.as_dict(),
            _ts(day, 22),
        )

        if i % 2 == 0:
            oid = f"gid://shopify/Order/{1000 + i}"
            shopify_edges.append(
                {
                    "cursor": f"c{i}",
                    "node": {
                        "id": oid,
                        "createdAt": _ts(day, 5),
                        "totalPriceSet": {
                            "shopMoney": {"amount": f"{72 + (i % 9) * 6:.2f}", "currencyCode": "SGD"}
                        },
                        "refunds": [],
                        "emailHash": TOKEN_A if i % 3 else TOKEN_B,
                        "phoneHash": TOKEN_C if i % 5 == 0 else TOKEN_A,
                        "shippingAddress": {"countryCode": "SG" if i % 4 else "MY"},
                        "lineItemCount": 1 + (i % 3),
                    },
                }
            )
        if i % 3 == 0:
            shopee_rows.append(
                {
                    "order_sn": f"SP{_iso(day).replace('-', '')}{i:02d}",
                    "currency": "SGD",
                    "escrow_amount": f"{48 + (i % 8) * 3:.2f}",
                    "payout_amount": f"{36 + (i % 8) * 2:.2f}",
                    "commission_fee": "5.80",
                    "actual_shipping_fee": "2.40",
                    "voucher_from_seller": "1.50",
                    "buyer_transaction_fee": "1.10",
                    "region": "SG" if i % 2 == 0 else "MY",
                    "order_date": _iso(day),
                    "payout_date": _iso(day + timedelta(days=7)),
                    "buyer_user_hash": TOKEN_A if i % 2 == 0 else _token(f"shopee-{i}"),
                }
            )
        if i % 4 == 0:
            lazada_rows.append(
                {
                    "order_id": f"LZ{_iso(day).replace('-', '')}{i:02d}",
                    "currency": "MYR",
                    "fee_currency": "SGD",
                    "gross": f"{95 + (i % 6) * 4:.2f}",
                    "commission": "2.20",
                    "shipping_fee": "1.00",
                    "seller_voucher": "0.40",
                    "payment_fee": "0.70",
                    "withholding_tax": "0.25",
                    "country": "MY",
                    "order_date": _iso(day),
                    "payout_date": _iso(day + timedelta(days=8)),
                    "buyer_hash": TOKEN_B if i % 8 == 0 else _token(f"lazada-{i}"),
                }
            )

    ws.ingest("meta", {"data": meta_rows, "paging": {"cursors": {}}})
    ws.ingest(
        "shopify",
        {"data": {"orders": {"edges": shopify_edges, "pageInfo": {"hasNextPage": False}}}},
    )
    ws.ingest(
        "shopee",
        {
            "error": "",
            "request_id": "harbor-demo",
            "sign": "0123456789abcdef0123456789abcdef",
            "response": {"payout_list": shopee_rows},
        },
    )
    ws.ingest("lazada", {"data": lazada_rows})

    for cluster in ws.identity.clusters():
        if len(cluster.members) > 1:
            ws.store.append(
                EventType.IDENTITY_LINKED,
                "identity",
                cluster.cluster_id,
                ws.identity.link_event_payload(cluster.cluster_id),
                _ts(START + timedelta(days=DAYS)),
            )

    ws.machines = [m1, m2]
    ws.geo_series = geo_series
    ws.treatment = list(geo_series[HARBOR_TREATED])
    ws.control = list(geo_series["MY"])
    ws.covariate = covariate
    ws.pre_t, ws.post_t = ws.treatment[:HARBOR_PRE_END], ws.treatment[HARBOR_PRE_END:]
    ws.pre_c, ws.post_c = ws.control[:HARBOR_PRE_END], ws.control[HARBOR_PRE_END:]
    donor_pre: list[float] = []
    for geo in HARBOR_DONORS:
        donor_pre.extend(geo_series[geo][:HARBOR_PRE_END])
    design = holdout_design(
        donor_pre,
        n_treatment=1,
        n_control=len(HARBOR_DONORS),
        target_att=HARBOR_INJECTED_ATT,
    )
    exp = Experiment("geo-sg-my", "Harbor SG vs donor pool", ["SG"], list(HARBOR_DONORS), design=design)
    exp.transition(ExperimentState.RUNNING)
    exp.transition(ExperimentState.COOLDOWN)
    exp.transition(ExperimentState.READOUT)
    ws.experiment = exp
    ws.store.append(
        EventType.EXPERIMENT_TRANSITIONED,
        "experiment",
        exp.experiment_id,
        exp.as_dict(),
        _ts(START + timedelta(days=DAYS)),
    )
    ws.seeded = True
    return ws


def harbor_recon_week(ws: Workspace) -> dict[str, Any]:
    """First Harbor week of daily recon, used as the hand-checked golden."""
    start, end = RECON_WEEK_START.isoformat(), RECON_WEEK_END.isoformat()
    week_spend = [s for s in ws.spend_days if start <= str(s["date"]) <= end]
    week_orders = [o for o in ws.orders if start <= str(o.get("captured_date") or "") <= end]
    week_book = settle_orders(week_orders)
    week_recon = reconcile(spend=week_spend, orders=week_orders, book=week_book)
    return {
        "workspace": WORKSPACE,
        "week": "2026-W24",
        "start": start,
        "end": end,
        "reporting_currency": "SGD",
        "notes": "Hand-checked: contribution = net - spend; unexplained = GMV - net - fees; MER = net / spend.",
        "rows": [r.as_dict() for r in week_recon.rows],
        "totals": week_recon.totals().as_dict(),
        "by_channel": {k: v.as_dict() for k, v in week_recon.by_channel().items()},
    }


def workspace_view(ws: Workspace) -> dict[str, Any]:
    book = settle_orders(ws.orders) if ws.orders else settle_orders([])
    mean_diff = estimate_geo_lift(ws.treatment, ws.control) if ws.treatment else None
    sc_estimate = None
    sc_fit = None
    if ws.geo_series and ws.treatment:
        sc_estimate, sc_fit = synthetic_control_lift(
            ws.geo_series,
            treated=HARBOR_TREATED,
            donors=list(HARBOR_DONORS),
            pre_end=HARBOR_PRE_END,
        )
    lift = sc_estimate or mean_diff
    cuped_res = cuped(ws.treatment, ws.covariate) if len(ws.treatment) >= 3 else None
    did_res = (
        estimate_did(ws.pre_t, ws.post_t, ws.pre_c, ws.post_c)
        if ws.pre_t and ws.post_t
        else None
    )
    freq = [1.2 + i * 0.08 for i in range(min(DAYS, 40))]
    ctr = [max(0.008, 0.042 - i * 0.0007) for i in range(len(freq))]
    curve = fit_change_point(freq, ctr)
    fat = fatigue_alert(curve, "ad-prospect")
    ads = ws.spend_by_channel.get("meta", 0)
    gross = sum(o["gross_minor"] if o["currency"] == "SGD" else int(o["gross_minor"] * 0.31) for o in ws.orders)
    recon = reconcile(spend=ws.spend_days, orders=ws.orders, book=book)
    alerts = collect_alerts(
        ads_spend_minor=ads,
        commerce_gross_minor=max(gross, 1),
        machines=ws.machines,
        estimate=lift,
        experiment_id=ws.experiment.experiment_id if ws.experiment else "none",
        link_count=len(ws.identity._links),
        node_count=len(ws.identity._nodes),
        book=book,
        fatigue=fat,
        recon=recon,
    )
    # Force at least one overspend machine into the board if classify says so
    points = [
        ChannelPoint("meta", max(ads, 1), max(int(ads * 1.6), 1), 40),
        ChannelPoint("shopee", 40_000, 90_000, 80),
        ChannelPoint("lazada", 25_000, 40_000, 20),
        ChannelPoint("shopify", 30_000, 70_000, 15),
    ]
    cons = Constraints(
        total_budget_minor=200_000,
        min_share={"meta": 0.15, "shopee": 0.15, "lazada": 0.1, "shopify": 0.1},
        max_share={"meta": 0.5, "shopee": 0.4, "lazada": 0.3, "shopify": 0.4},
    )
    greedy = greedy_allocate(points, cons)
    shifted = shift_mix(points, "meta", "shopee", 0.2)
    pre_mean = (
        sum(ws.treatment[:HARBOR_PRE_END]) / HARBOR_PRE_END if ws.treatment else 1.0
    )
    scenario = evaluate_scenario(
        name="shift 20% Meta → Shopee",
        allocation=Allocation(mix=shifted, total=sum(shifted.values()), notes=["slider"]),
        orders=ws.orders,
        current_spend={
            "meta": max(ads, 1),
            "shopee": 40_000,
            "lazada": 25_000,
            "shopify": 30_000,
        },
        att=sc_estimate.lift if sc_estimate else 0.0,
        pre_mean=pre_mean,
        treated_channel="meta",
    )
    snap = ws.store.snapshot(limit=80)
    brief = render_json(
        BriefInputs(
            workspace=WORKSPACE,
            net_payout_minor=book.net_total(),
            by_channel=book.by_channel(),
            spend_minor=ads,
            lift={
                **(lift.as_dict() if lift else {}),
                "cuped_adjusted_mean": cuped_res.adjusted_mean if cuped_res else None,
                "cuped_raw_var": cuped_res.raw_var if cuped_res else None,
                "cuped_adjusted_var": cuped_res.adjusted_var if cuped_res else None,
                "did": did_res.did if did_res else None,
                "mean_diff": mean_diff.lift if mean_diff else None,
            },
            pacing=[m.as_dict() for m in ws.machines],
            alerts=[a.as_dict() for a in alerts],
            identity_clusters=ws.identity.cluster_count(),
            ledger_count=snap.count,
            last_hash=snap.last_hash,
            scenario=scenario.as_dict(),
            recon=recon.as_dict(),
            design=ws.experiment.design if ws.experiment else None,
        )
    )
    return {
        "workspace": WORKSPACE,
        "brand": "Harbor & Co",
        "days": DAYS,
        "channels": ["meta", "shopify", "shopee", "lazada"],
        "seeded": ws.seeded,
        "ledger": {
            "count": snap.count,
            "last_hash": snap.last_hash,
            "by_type": snap.by_type,
            "by_source": snap.by_source,
            "events": [e.to_dict() for e in snap.events],
        },
        "ingest": {"quarantine": ws.quarantine},
        "identity": [c.__dict__ for c in ws.identity.clusters()],
        "waterfall": {
            "net_payout_minor": book.net_total(),
            "by_channel": book.by_channel(),
            "items": [i.as_dict() for i in book.items],
        },
        "experiments": {
            "experiment": ws.experiment.as_dict() if ws.experiment else None,
            "geo_lift": lift.as_dict() if lift else None,
            "mean_diff": mean_diff.as_dict() if mean_diff else None,
            "synthetic_control": sc_fit.as_dict() if sc_fit else None,
            "cuped": cuped_res.as_dict() if cuped_res else None,
            "did": did_res.as_dict() if did_res else None,
            "treatment": ws.treatment,
            "control": ws.control,
            "geo_series": ws.geo_series,
            "synthetic": sc_fit.synthetic if sc_fit else [],
            "dates": [_iso(START + timedelta(days=i)) for i in range(len(ws.treatment))],
            "pre_end": HARBOR_PRE_END,
            "injected_att": HARBOR_INJECTED_ATT,
            "design": ws.experiment.design if ws.experiment else None,
        },
        "pacing": [m.as_dict() for m in ws.machines],
        "scenarios": {
            "greedy": {"mix": greedy.mix, "notes": greedy.notes, "total": greedy.total},
            "shift": scenario.as_dict(),
        },
        "alerts": [a.as_dict() for a in alerts],
        "fatigue": curve.as_dict(),
        "recon": recon.as_dict(),
        "brief": brief,
    }
