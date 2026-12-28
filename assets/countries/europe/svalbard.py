# This module contains the terrain layer definitions and geographical bounds for Svalbard.
# Checked 2026-12-28: no LiDAR; the Norwegian Polar Institute's model (photogrammetric) via Mapterhorn is the best.
from ._common import add_bounds, box, load_outlines, mapterhorn

outlines = load_outlines('svalbard')   # coastline S1000 (c) Norsk Polarinstitutt, CC BY 4.0, simplified to 120 m
bounds = {'svalbard': box(outlines, ['svalbard'])}

terrain_layers = {
    'sj_dem': mapterhorn(['svalbard'], 13, 'S0 Terrengmodell &copy; Norsk Polarinstitutt, CC BY 4.0', fallbackFor=['SJ'],
                         fallbackFrom=99),
}
add_bounds(terrain_layers, outlines)
layer_logic = {'svalbard': {'0': ['sj_dem']}}

country = {'id': 'SJ', 'name': 'Spitzbergen (Svalbard)'}
base_relief = {'layers': ['sj_dem'], 'name': 'Relief', 'resolution': '5 m', 'source': 'Norsk Polarinstitutt via Mapterhorn, kein LiDAR'}
regions = []
