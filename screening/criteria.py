"""The deterministic screening engine.

Every acquisition criterion is one small, named function returning a CheckResult (pass/fail + the
exact reason and the value it saw). This is deliberately NOT done by the LLM: screening must be
auditable and reproducible, so the constraint maths is plain Python. The LLM only *narrates* these
results in the final report.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class CheckResult:
    name: str
    passed: bool
    reason: str
    value: object = None


@dataclass
class Criteria:
    """Acquisition criteria parsed from the natural-language brief."""
    min_hectares: float = 15.0
    allowed_zones: tuple[str, ...] = ("Low density residential", "Medium density residential")
    min_median_price: float = 620_000.0
    allow_koala_overlay: bool = False
    max_mean_slope_deg: float = 12.0
    allow_flood: bool = False
    max_veg_fraction: float = 0.25  # max share of the lot under regulated vegetation


@dataclass
class Site:
    """A candidate lot with the attributes gathered by the source layer queries."""
    lot_id: str
    suburb: str
    area_ha: float
    zone: str
    median_price: float
    koala_overlay: bool
    in_flood_area: bool
    veg_fraction: float
    mean_slope_deg: float
    max_slope_deg: float
    checks: list[CheckResult] = field(default_factory=list)
    score: float = 0.0


def _zone_matches(zone: str, allowed: tuple[str, ...]) -> bool:
    z = zone.strip().lower()
    return any(z == a.strip().lower() for a in allowed)


def screen(site: Site, crit: Criteria) -> Site:
    """Run every criterion against the site; attach results and a score. A site PASSES only if every
    hard criterion passes. Score (0-100) ranks the survivors by how comfortably they clear."""
    c: list[CheckResult] = []

    c.append(CheckResult(
        "Land size", site.area_ha >= crit.min_hectares,
        f"{site.area_ha:.1f} ha vs minimum {crit.min_hectares:.0f} ha", site.area_ha))

    c.append(CheckResult(
        "Zoning", _zone_matches(site.zone, crit.allowed_zones),
        f"zoned '{site.zone}'; allowed: {', '.join(crit.allowed_zones)}", site.zone))

    c.append(CheckResult(
        "Median house price", site.median_price >= crit.min_median_price,
        f"${site.median_price:,.0f} vs minimum ${crit.min_median_price:,.0f}", site.median_price))

    c.append(CheckResult(
        "Koala habitat overlay",
        crit.allow_koala_overlay or not site.koala_overlay,
        "no koala overlay" if not site.koala_overlay else "INTERSECTS koala habitat area",
        site.koala_overlay))

    c.append(CheckResult(
        "Topography", site.mean_slope_deg <= crit.max_mean_slope_deg,
        f"mean slope {site.mean_slope_deg:.1f}° (max {site.max_slope_deg:.1f}°) "
        f"vs limit {crit.max_mean_slope_deg:.0f}°", site.mean_slope_deg))

    c.append(CheckResult(
        "Vegetation constraint", site.veg_fraction <= crit.max_veg_fraction,
        f"{site.veg_fraction*100:.0f}% under regulated vegetation vs limit "
        f"{crit.max_veg_fraction*100:.0f}%", site.veg_fraction))

    c.append(CheckResult(
        "Flood", crit.allow_flood or not site.in_flood_area,
        "outside mapped flood hazard area" if not site.in_flood_area
        else "within mapped flood hazard area", site.in_flood_area))

    site.checks = c
    site.score = _score(site, crit) if all(x.passed for x in c) else 0.0
    return site


def _score(site: Site, crit: Criteria) -> float:
    """Rank survivors: bigger margin above the thresholds = better. 0-100."""
    size_margin = min((site.area_ha - crit.min_hectares) / crit.min_hectares, 1.0)
    price_margin = min((site.median_price - crit.min_median_price) / crit.min_median_price, 1.0)
    slope_headroom = max(0.0, (crit.max_mean_slope_deg - site.mean_slope_deg)
                         / crit.max_mean_slope_deg)
    veg_headroom = max(0.0, (crit.max_veg_fraction - site.veg_fraction) / crit.max_veg_fraction)
    return round(100 * (0.35 * size_margin + 0.25 * price_margin
                        + 0.25 * slope_headroom + 0.15 * veg_headroom), 1)


def passes(site: Site) -> bool:
    return bool(site.checks) and all(c.passed for c in site.checks)
