"""Identity graph: lock around link writes, transitive merge."""

from __future__ import annotations

import threading
from dataclasses import dataclass, field
from typing import Any

from liftline.identity.match import MatchEvidence, match_records, should_link
from liftline.identity.normalize import normalize_token
from liftline.types import EventType


@dataclass
class IdentityNode:
    node_id: str
    tokens: set[str] = field(default_factory=set)
    orders: set[str] = field(default_factory=set)
    geos: set[str] = field(default_factory=set)
    sources: set[str] = field(default_factory=set)


@dataclass
class Cluster:
    cluster_id: str
    members: list[str]
    tokens: list[str]
    orders: list[str]
    evidence: list[dict[str, Any]]


class IdentityGraph:
    def __init__(self, *, threshold: float = 0.45) -> None:
        self.threshold = threshold
        self._lock = threading.RLock()
        self._parent: dict[str, str] = {}
        self._nodes: dict[str, IdentityNode] = {}
        self._token_index: dict[str, str] = {}
        self._links: list[MatchEvidence] = []
        self._seq = 0

    def _find(self, x: str) -> str:
        while self._parent[x] != x:
            self._parent[x] = self._parent[self._parent[x]]
            x = self._parent[x]
        return x

    def _union(self, a: str, b: str) -> str:
        ra, rb = self._find(a), self._find(b)
        if ra == rb:
            return ra
        self._parent[rb] = ra
        na, nb = self._nodes[ra], self._nodes[rb]
        na.tokens |= nb.tokens
        na.orders |= nb.orders
        na.geos |= nb.geos
        na.sources |= nb.sources
        return ra

    def observe(
        self,
        *,
        source: str,
        external_id: str,
        tokens: list[str | None],
        geo: str | None = None,
    ) -> str:
        cleaned: set[str] = set()
        for token in tokens:
            norm = normalize_token(token) if token else None
            if norm:
                cleaned.add(norm)
        node_id = f"{source}:{external_id}"
        with self._lock:
            if node_id not in self._nodes:
                self._parent[node_id] = node_id
                self._nodes[node_id] = IdentityNode(node_id=node_id)
            node = self._nodes[node_id]
            node.tokens |= cleaned
            node.orders.add(external_id)
            node.sources.add(source)
            if geo:
                node.geos.add(geo)
            root = self._find(node_id)
            for token in cleaned:
                existing = self._token_index.get(token)
                if existing and existing != node_id:
                    evidence = match_records(
                        self._nodes[self._find(existing)].tokens,
                        node.tokens,
                        shared_order=None,
                        shared_geo=geo if geo in self._nodes[self._find(existing)].geos else None,
                    )
                    if should_link(evidence, self.threshold):
                        self._links.append(evidence)
                        root = self._union(existing, node_id)
                self._token_index[token] = node_id
            # transitive: compare against other roots sharing a geo + one token prefix bucket
            for other_id, other in list(self._nodes.items()):
                if other_id == node_id:
                    continue
                if self._find(other_id) == self._find(node_id):
                    continue
                evidence = match_records(
                    other.tokens,
                    node.tokens,
                    shared_order=next(iter(other.orders & node.orders), None),
                    shared_geo=next(iter(other.geos & node.geos), None),
                )
                if should_link(evidence, self.threshold):
                    self._links.append(evidence)
                    root = self._union(other_id, node_id)
            return self._find(root)

    def clusters(self) -> list[Cluster]:
        with self._lock:
            groups: dict[str, list[str]] = {}
            for node_id in self._nodes:
                groups.setdefault(self._find(node_id), []).append(node_id)
            out: list[Cluster] = []
            for cid, members in sorted(groups.items()):
                root = self._nodes[cid]
                evidence = [
                    {"score": e.score, "reasons": list(e.reasons)}
                    for e in self._links
                    if True
                ]
                out.append(
                    Cluster(
                        cluster_id=cid,
                        members=sorted(members),
                        tokens=sorted(root.tokens),
                        orders=sorted(root.orders),
                        evidence=evidence[:12],
                    )
                )
            return out

    def cluster_count(self) -> int:
        return len({self._find(n) for n in self._nodes})

    def link_event_payload(self, cluster_id: str) -> dict[str, Any]:
        cluster = next(c for c in self.clusters() if c.cluster_id == cluster_id)
        return {
            "event_type": EventType.IDENTITY_LINKED.value,
            "cluster_id": cluster.cluster_id,
            "members": cluster.members,
            "token_count": len(cluster.tokens),
        }
