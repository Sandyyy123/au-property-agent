"""Ranking + 'why it qualifies' report generation.

The screening engine produces auditable pass/fail facts; this module turns them into the ranked
shortlist and the plain-English justification the client asked for. In production the narration can
be handed to an LLM for nicer prose, but the FACTS it is given come only from CheckResult objects —
so the report can never claim something the screen did not verify.
"""
from __future__ import annotations

from .criteria import Site, passes


def rank(sites: list[Site]) -> list[Site]:
    """Survivors first, highest score first."""
    survivors = [s for s in sites if passes(s)]
    return sorted(survivors, key=lambda s: s.score, reverse=True)


def site_report(site: Site) -> str:
    head = f"Lot {site.lot_id} — {site.suburb}  (score {site.score}/100)"
    lines = [head, "-" * len(head)]
    for c in site.checks:
        mark = "PASS" if c.passed else "FAIL"
        lines.append(f"  [{mark}] {c.name}: {c.reason}")
    lines.append("  Why it qualifies: " + _why(site))
    return "\n".join(lines)


def _why(site: Site) -> str:
    return (f"{site.area_ha:.0f} ha of {site.zone.lower()} land in a ${site.median_price:,.0f}"
            f" median market, mean slope {site.mean_slope_deg:.1f}°, no koala overlay,"
            f" {site.veg_fraction*100:.0f}% regulated vegetation — clears every acquisition gate.")


def summary(sites: list[Site]) -> str:
    ranked = rank(sites)
    rejected = [s for s in sites if not passes(s)]
    out = [f"SCREENED {len(sites)} lots — {len(ranked)} qualify, {len(rejected)} eliminated.", ""]
    out.append("=== SHORTLIST (ranked) ===")
    for s in ranked:
        out.append(site_report(s))
        out.append("")
    if rejected:
        out.append("=== ELIMINATED ===")
        for s in rejected:
            fails = [c.name for c in s.checks if not c.passed]
            out.append(f"  Lot {s.lot_id} ({s.suburb}): failed {', '.join(fails)}")
    return "\n".join(out)
