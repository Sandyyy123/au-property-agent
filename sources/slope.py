"""Derive terrain steepness for a lot from an elevation grid.

'Not excessively steep or hilly' and 'review contour/topography' become a single auditable number:
the mean (and max) slope in degrees across the lot, computed from a Digital Elevation Model.

In live mode the DEM tile comes from a state elevation service (e.g. ELVIS / state LiDAR DEM); here
the maths is real and runs on any 2-D grid so the screening logic is fully testable offline.
"""
from __future__ import annotations

import math


def slope_grid_degrees(elevations: list[list[float]], cell_size_m: float) -> list[list[float]]:
    """Slope in degrees at each interior cell, via the Horn 3x3 gradient method (the standard GIS
    approach used by ArcGIS/GDAL). Border cells are skipped."""
    rows, cols = len(elevations), len(elevations[0])
    out = [[0.0] * cols for _ in range(rows)]
    for r in range(1, rows - 1):
        for c in range(1, cols - 1):
            z = elevations
            dzdx = ((z[r - 1][c + 1] + 2 * z[r][c + 1] + z[r + 1][c + 1])
                    - (z[r - 1][c - 1] + 2 * z[r][c - 1] + z[r + 1][c - 1])) / (8 * cell_size_m)
            dzdy = ((z[r + 1][c - 1] + 2 * z[r + 1][c] + z[r + 1][c + 1])
                    - (z[r - 1][c - 1] + 2 * z[r - 1][c] + z[r - 1][c + 1])) / (8 * cell_size_m)
            out[r][c] = math.degrees(math.atan(math.hypot(dzdx, dzdy)))
    return out


def slope_stats(elevations: list[list[float]], cell_size_m: float) -> dict[str, float]:
    """Mean and max slope (degrees) over the interior of the grid."""
    grid = slope_grid_degrees(elevations, cell_size_m)
    vals = [grid[r][c] for r in range(1, len(grid) - 1) for c in range(1, len(grid[0]) - 1)]
    if not vals:
        return {"mean_slope_deg": 0.0, "max_slope_deg": 0.0}
    return {"mean_slope_deg": sum(vals) / len(vals), "max_slope_deg": max(vals)}
