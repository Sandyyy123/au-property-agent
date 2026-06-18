"""Offline fixtures so the full pipeline runs end-to-end with no network or credentials.

These mimic the attributes the source-layer queries would return for a handful of Queensland lots,
so a reviewer can see the REAL screening logic make pass/fail/rank decisions without any keys.
"""
from screening.criteria import Site

DEMO_SITES = [
    Site(lot_id="12/RP905112", suburb="Park Ridge",   area_ha=22.4, zone="Low density residential",
         median_price=712_000, koala_overlay=False, in_flood_area=False,
         veg_fraction=0.08, mean_slope_deg=4.2, max_slope_deg=9.1),
    Site(lot_id="3/SP214880",  suburb="Greenbank",    area_ha=31.0, zone="Medium density residential",
         median_price=668_000, koala_overlay=False, in_flood_area=False,
         veg_fraction=0.18, mean_slope_deg=7.8, max_slope_deg=15.3),
    Site(lot_id="7/RP801244",  suburb="Pimpama",      area_ha=18.6, zone="Low density residential",
         median_price=640_000, koala_overlay=True,  in_flood_area=False,
         veg_fraction=0.12, mean_slope_deg=3.1, max_slope_deg=6.0),   # fails: koala overlay
    Site(lot_id="2/SP118093",  suburb="Maudsland",    area_ha=26.7, zone="Low density residential",
         median_price=731_000, koala_overlay=False, in_flood_area=False,
         veg_fraction=0.31, mean_slope_deg=16.4, max_slope_deg=28.9), # fails: slope + veg
    Site(lot_id="9/RP740551",  suburb="Logan Reserve",area_ha=11.2, zone="Low density residential",
         median_price=655_000, koala_overlay=False, in_flood_area=False,
         veg_fraction=0.05, mean_slope_deg=2.9, max_slope_deg=5.5),   # fails: too small
    Site(lot_id="4/SP330017",  suburb="Yarrabilba",   area_ha=29.3, zone="Emerging community",
         median_price=690_000, koala_overlay=False, in_flood_area=True,
         veg_fraction=0.10, mean_slope_deg=5.0, max_slope_deg=11.0),  # fails: zone + flood
]
