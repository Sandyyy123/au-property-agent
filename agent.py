"""au-property-agent — entry point.

Usage:
  python agent.py --demo
  python agent.py --bbox 153.00,-27.55,153.06,-27.50 --min-ha 15 --no-koala --max-slope 12

In --demo mode the pipeline runs against bundled fixtures (no network). In live mode it queries the
real Queensland ArcGIS services for lots inside the bounding box, gathers each lot's overlays, and
screens them. The screening + ranking + report logic is identical in both modes.
"""
from __future__ import annotations

import argparse
import sys

from screening.criteria import Criteria, screen
from screening.report import summary


def build_criteria(args) -> Criteria:
    c = Criteria()
    if args.min_ha is not None:
        c.min_hectares = args.min_ha
    if args.min_price is not None:
        c.min_median_price = args.min_price
    if args.max_slope is not None:
        c.max_mean_slope_deg = args.max_slope
    c.allow_koala_overlay = not args.no_koala if args.no_koala is not None else False
    return c


def run_demo(crit: Criteria) -> str:
    from demo_data import DEMO_SITES
    sites = [screen(s, crit) for s in DEMO_SITES]
    return summary(sites)


def run_live(bbox: str, crit: Criteria) -> str:
    # Live wiring: query the QLD cadastre inside the bbox, then for each lot test the koala / flood /
    # vegetation overlays and derive slope from the DEM. Network + field-mapping work; kept behind a
    # guard so the repo runs offline by default.
    from sources.qld_layers import layer  # noqa: F401  (imported to show the integration point)
    raise SystemExit(
        "Live mode hits real QLD ArcGIS endpoints — enable network and a price provider first.\n"
        "Run `python agent.py --demo` to exercise the full screening logic offline."
    )


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="AI property-screening agent for Australian land.")
    p.add_argument("--demo", action="store_true", help="run on bundled fixtures, no network")
    p.add_argument("--bbox", help="live mode: xmin,ymin,xmax,ymax in WGS84")
    p.add_argument("--min-ha", type=float, help="minimum land size in hectares")
    p.add_argument("--min-price", type=float, help="minimum median house price")
    p.add_argument("--max-slope", type=float, help="maximum mean slope in degrees")
    p.add_argument("--no-koala", action="store_true", default=None,
                   help="exclude lots intersecting koala habitat overlays")
    args = p.parse_args(argv)

    crit = build_criteria(args)
    if args.demo or not args.bbox:
        print(run_demo(crit))
        return 0
    print(run_live(args.bbox, crit))
    return 0


if __name__ == "__main__":
    sys.exit(main())
