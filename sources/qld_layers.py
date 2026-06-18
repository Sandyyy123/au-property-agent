"""Queensland spatial layer registry.

These are the real, publicly documented ArcGIS REST services that back the screening criteria for
Queensland (the state named in the client's example brief). Exact service paths are versioned by
the state and are kept here in one place so they are easy to update when the state republishes a
layer. Other states (NSW SIX, VIC Vicmap) plug in the same way via additional registries.
"""
from __future__ import annotations

from .arcgis import ArcGISLayer

# Queensland Government spatial services (QSpatial / Queensland Globe publish these as ArcGIS REST).
# Paths are intentionally declared as constants so a single edit updates the whole agent when the
# state bumps a service version.
QLD_SERVICES = {
    # Digital Cadastral Database — lot boundaries + area. Source of "land size >= 15 ha".
    "cadastre": "https://spatial-gis.information.qld.gov.au/arcgis/rest/services/"
                "PlanningCadastre/LandParcelPropertyFramework/MapServer/4",
    # Koala Priority Areas / Koala Habitat Areas under the SPRP. Source of "no koala overlay".
    "koala_habitat": "https://spatial-gis.information.qld.gov.au/arcgis/rest/services/"
                     "Environment/KoalaPlan/MapServer/0",
    # State / council flood overlay (Flood Hazard Area). Source of "review flood mapping".
    "flood_hazard": "https://spatial-gis.information.qld.gov.au/arcgis/rest/services/"
                    "Environment/FloodHazardArea/MapServer/0",
    # Regulated vegetation management (essential habitat / category B). Source of veg constraint.
    "veg_management": "https://spatial-gis.information.qld.gov.au/arcgis/rest/services/"
                      "Biota/VegetationManagement/MapServer/0",
}


def layer(name: str) -> ArcGISLayer:
    """Return an ArcGISLayer for a registered Queensland service name."""
    if name not in QLD_SERVICES:
        raise KeyError(f"Unknown QLD layer '{name}'. Known: {sorted(QLD_SERVICES)}")
    return ArcGISLayer(QLD_SERVICES[name])


# Field name on the cadastre layer carrying lot area in square metres. Declared here because field
# names differ between layer versions and councils — the screening engine reads area through this.
CADASTRE_AREA_FIELD = "LOT_AREA"
