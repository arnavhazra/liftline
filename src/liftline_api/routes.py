"""Workspace, ingest, ledger, identity, waterfall, experiments, pacing, scenarios, alerts, brief."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from liftline.allocator import evaluate_scenario, shift_mix
from liftline.allocator.constraints import ChannelPoint
from liftline.allocator.greedy import Allocation
from liftline.demo import workspace_view
from liftline_api.demo import STATE

router = APIRouter()


class IngestBody(BaseModel):
    channel: str
    payload: dict[str, Any]


class ScenarioBody(BaseModel):
    source: str = "meta"
    destination: str = "shopee"
    fraction: float = Field(0.2, ge=0.0, le=1.0)


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "product": "liftline"}


@router.post("/demo/seed")
def seed() -> dict[str, Any]:
    return STATE.seed()


@router.get("/workspace")
def workspace() -> dict[str, Any]:
    """Return Harbor & Co, seeding the in-memory workspace on first call."""
    return STATE.view()


@router.post("/ingest")
def ingest(body: IngestBody) -> dict[str, Any]:
    ws = STATE.require()
    try:
        result = ws.ingest(body.channel, body.payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    ws.settle()
    return result


@router.get("/ledger")
def ledger(source: str | None = None, limit: int = 200) -> dict[str, Any]:
    ws = STATE.require()
    snap = ws.store.snapshot(source=source, limit=limit)
    return {
        "count": snap.count,
        "last_hash": snap.last_hash,
        "by_type": snap.by_type,
        "by_source": snap.by_source,
        "events": [e.to_dict() for e in snap.events],
    }


@router.get("/identity")
def identity() -> dict[str, Any]:
    ws = STATE.require()
    clusters = ws.identity.clusters()
    return {
        "cluster_count": len(clusters),
        "clusters": [
            {
                "cluster_id": c.cluster_id,
                "members": c.members,
                "tokens": c.tokens,
                "orders": c.orders,
                "evidence": c.evidence,
            }
            for c in clusters
        ],
    }


@router.get("/waterfall")
def waterfall(order_id: str | None = None) -> dict[str, Any]:
    view = STATE.view()
    items = view["waterfall"]["items"]
    if order_id:
        items = [i for i in items if i["order_id"] == order_id]
        if not items:
            raise HTTPException(status_code=404, detail="payout not found")
    return {
        "net_payout_minor": view["waterfall"]["net_payout_minor"],
        "by_channel": view["waterfall"]["by_channel"],
        "items": items,
    }


@router.get("/recon")
def recon() -> dict[str, Any]:
    return STATE.view()["recon"]


@router.get("/experiments")
def experiments() -> dict[str, Any]:
    return STATE.view()["experiments"]


@router.get("/pacing")
def pacing() -> dict[str, Any]:
    return {"campaigns": STATE.view()["pacing"]}


@router.get("/scenarios")
def scenarios() -> dict[str, Any]:
    return STATE.view()["scenarios"]


@router.post("/scenarios")
def run_scenario(body: ScenarioBody) -> dict[str, Any]:
    ws = STATE.require()
    view = workspace_view(ws)
    spend = {
        "meta": ws.spend_by_channel.get("meta", 1),
        "shopee": 40_000,
        "lazada": 25_000,
        "shopify": 30_000,
    }
    points = [ChannelPoint(ch, amt, amt, 10) for ch, amt in spend.items()]
    mix = shift_mix(points, body.source, body.destination, body.fraction)
    sc = view["experiments"].get("synthetic_control") or {}
    treated = view["experiments"].get("treatment") or []
    pre_end = int(view["experiments"].get("pre_end") or 15)
    pre_mean = (sum(treated[:pre_end]) / pre_end) if treated else 1.0
    result = evaluate_scenario(
        name=f"shift {int(body.fraction * 100)}% {body.source} → {body.destination}",
        allocation=Allocation(mix=mix, total=sum(mix.values()), notes=["console"]),
        orders=ws.orders,
        current_spend=spend,
        att=float(sc.get("att") or 0.0),
        pre_mean=pre_mean,
        treated_channel=body.source,
    )
    return {"baseline": view["scenarios"]["shift"], "requested": result.as_dict()}


@router.get("/alerts")
def alerts() -> dict[str, Any]:
    view = STATE.view()
    return {"alerts": view["alerts"], "fatigue": view["fatigue"]}


@router.get("/brief")
def brief() -> dict[str, Any]:
    return STATE.view()["brief"]
