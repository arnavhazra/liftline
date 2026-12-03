"""In-process Harbor workspace. Demo seeder; no API keys."""

from __future__ import annotations

from dataclasses import dataclass

from liftline.demo import Workspace, seed_harbor, workspace_view
from liftline.ledger import LedgerStore


@dataclass
class DemoState:
    workspace: Workspace | None = None

    def seed(self) -> dict:
        self.workspace = seed_harbor(LedgerStore(workspace_id="harbor"))
        self.workspace.settle()
        return workspace_view(self.workspace)

    def require(self) -> Workspace:
        if self.workspace is None or not self.workspace.seeded:
            self.seed()
        assert self.workspace is not None
        return self.workspace

    def view(self) -> dict:
        return workspace_view(self.require())


# GET /workspace calls STATE.view(), which seeds Harbor & Co when workspace is None.
STATE = DemoState()


def seed_demo() -> dict:
    return STATE.seed()
