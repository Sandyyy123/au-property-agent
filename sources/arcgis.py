"""Generic ArcGIS REST FeatureServer / MapServer query client.

Australian state spatial portals (QLD QSpatial, NSW SIX, VIC Vicmap) expose their planning and
environmental layers as ArcGIS REST services. This is the deterministic backbone of the agent:
given a geometry, we ask the layer "what features intersect here?" and get auditable answers.
"""
from __future__ import annotations

import json
from typing import Any
from urllib.parse import urlencode
from urllib.request import urlopen


class ArcGISLayer:
    """A single ArcGIS REST layer (.../FeatureServer/<id> or .../MapServer/<id>)."""

    def __init__(self, url: str, timeout: int = 30):
        self.url = url.rstrip("/")
        self.timeout = timeout

    def query(
        self,
        geometry: dict | None = None,
        geometry_type: str = "esriGeometryEnvelope",
        where: str = "1=1",
        out_fields: str = "*",
        return_geometry: bool = True,
    ) -> list[dict[str, Any]]:
        """Return the features (attributes + geometry) intersecting `geometry`."""
        params = {
            "where": where,
            "outFields": out_fields,
            "returnGeometry": str(return_geometry).lower(),
            "spatialRel": "esriSpatialRelIntersects",
            "outSR": "4326",
            "f": "json",
        }
        if geometry is not None:
            params["geometry"] = json.dumps(geometry)
            params["geometryType"] = geometry_type
            params["inSR"] = "4326"
        endpoint = f"{self.url}/query?{urlencode(params)}"
        with urlopen(endpoint, timeout=self.timeout) as resp:
            data = json.loads(resp.read().decode())
        if "error" in data:
            raise RuntimeError(f"ArcGIS error from {self.url}: {data['error']}")
        return data.get("features", [])

    def intersects(self, geometry: dict, geometry_type: str = "esriGeometryPolygon") -> bool:
        """True if ANY feature of this layer intersects the geometry. Used for overlay checks
        (e.g. 'does this lot touch a koala habitat area?')."""
        feats = self.query(
            geometry=geometry,
            geometry_type=geometry_type,
            out_fields="",
            return_geometry=False,
        )
        return len(feats) > 0


def envelope(xmin: float, ymin: float, xmax: float, ymax: float) -> dict:
    """Build an esriGeometryEnvelope (a bounding box) in WGS84."""
    return {"xmin": xmin, "ymin": ymin, "xmax": xmax, "ymax": ymax,
            "spatialReference": {"wkid": 4326}}
