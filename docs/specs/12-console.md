# Spec 12 — Console

App: [console/](../../console/) React 19 + Vite 6. Custom layout in [console/src/ops.css](../../console/src/ops.css). Left nav of tools, not “Dashboard / Analytics / Campaigns / Chat”.

Screens (all wired, fixture-backed):

- [Load demo](../../console/src/screens/LoadDemo.tsx)
- [Ingest](../../console/src/screens/Ingest.tsx)
- [Ledger](../../console/src/screens/Ledger.tsx)
- [Identity](../../console/src/screens/Identity.tsx)
- [Waterfall](../../console/src/screens/Waterfall.tsx)
- [Recon](../../console/src/screens/Recon.tsx)
- [Experiments](../../console/src/screens/Experiments.tsx)
- [Pacing](../../console/src/screens/Pacing.tsx)
- [Scenarios](../../console/src/screens/Scenarios.tsx)
- [Alerts](../../console/src/screens/Alerts.tsx)
- [Brief](../../console/src/screens/Brief.tsx)

Shell: [console/src/App.tsx](../../console/src/App.tsx). API client: [console/src/api.ts](../../console/src/api.ts). View-models: [console/src/format.ts](../../console/src/format.ts). Tests: [console/src/format.test.ts](../../console/src/format.test.ts).
