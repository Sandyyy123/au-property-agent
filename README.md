> **⚠️ Proprietary — All Rights Reserved.** © 2026 Sandeep Grover. This repository is licensed to Sandeep Grover and may **not** be used, run, copied, modified, distributed, or used to train models without prior written permission. Public visibility does not grant a license. See [LICENSE](LICENSE).

---

# au-property-agent

An autonomous **AI property-screening agent for Australian land acquisition**. It searches for
candidate development sites, queries live planning / mapping / environmental spatial data, screens
each site against acquisition criteria, ranks the survivors, and writes a summary report explaining
*why* each site qualifies.

Built as a demonstration of the architecture proposed for the Upwork brief
"AI Assistant / AI Agent for Australian Property Searching".

## Why a hybrid architecture (not a single chatbot)

Australian planning data lives in two very different places:

1. **Government spatial services with real APIs** — Queensland (QSpatial / Queensland Globe),
   NSW (SIX Maps / ePlanning), VIC (Vicmap) and most state environment departments publish their
   layers as **ArcGIS REST / OGC WFS** endpoints. Lot size, zoning, koala habitat, flood and
   vegetation overlays can be queried *directly and deterministically* — no scraping, no guessing.
   This is the reliable backbone of the agent.

2. **Portals with no public API** — Archistar, some council planning portals, and a few council
   mapping systems are SaaS behind a login. These are handled with **Playwright browser automation**
   driving the client's own authenticated session.

A single LLM (the *orchestrator*) parses the natural-language instruction, decides which data
sources to hit, and writes the final human-readable report. The actual constraint checks run as
**deterministic Python** so the numbers are auditable, not hallucinated.

```
Natural-language brief
        │
        ▼
  LLM orchestrator  ──►  parses criteria (size, zone, price, overlays, slope)
        │
        ▼
  Source router
   ├── ArcGIS REST / WFS  (cadastre, zoning, koala, flood, vegetation)   ← deterministic API
   ├── DEM / contour      (slope from elevation grid)                    ← deterministic API
   ├── Playwright driver  (Archistar, council portals w/o API)           ← browser automation
   └── Price source       (median by suburb)                             ← API / licensed feed
        │
        ▼
  Screening engine  ──►  pass/fail per criterion, per lot   (criteria.py)
        │
        ▼
  Ranking + report  ──►  ranked shortlist + "why it qualifies"  (report.py)
```

## What runs in this repo

- `agent.py` — entry point. Takes a brief, runs the pipeline, prints a ranked report.
- `sources/arcgis.py` — generic ArcGIS REST FeatureServer query client (live, real endpoints).
- `sources/qld_layers.py` — Queensland layer registry: cadastre, koala habitat, zoning, flood.
- `sources/slope.py` — derives mean/max slope for a lot from an elevation grid.
- `screening/criteria.py` — the deterministic constraint engine (the heart of the screening).
- `screening/report.py` — ranking + natural-language "why it qualifies" generator.
- `demo_data.py` — offline fixtures so the pipeline runs end-to-end with **no network/keys**.

## Run it

```bash
pip install -r requirements.txt

# Offline demo (no network, deterministic) — runs the full screen on sample lots:
python agent.py --demo

# Live mode (hits real Queensland ArcGIS endpoints for a bounding box):
python agent.py --bbox 153.00,-27.55,153.06,-27.50 --min-ha 15 --no-koala --max-slope 12
```

`--demo` is the safe path for a reviewer: it exercises the *real* screening logic against bundled
fixtures, so you can see the pass/fail reasoning without any credentials.

## What is genuinely hard (stated honestly)

- **Archistar has no public API.** Interaction is browser automation on the client's paid login,
  which is brittle to UI changes. Where a state ArcGIS layer gives the same data, the agent prefers
  the API.
- **Zoning is per-council.** ~560 LGAs, not one schema. The agent ships a registry of the
  API-backed councils and falls back to Playwright for the rest.
- **Median house price** at a useful granularity needs a licensed feed (CoreLogic/Domain/REA) or
  careful sourcing; it is modelled here as a pluggable provider.

## Status

Demonstration scaffold. The ArcGIS client, slope derivation, screening engine and report generator
are real and runnable; the price provider and the Playwright portal drivers are interface stubs
with documented integration points.
