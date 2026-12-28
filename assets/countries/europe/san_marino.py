# This module contains the terrain layer definitions and geographical bounds for San Marino.
# Checked 2026-12-28: no LiDAR found; TINITALY (10 m) via Mapterhorn is the best open model.
from ._common import add_bounds, base, box, load_outlines

outlines = load_outlines('san_marino')   # geoBoundaries ADM1 (OpenStreetMap 2017), ODbL, fitted to Italy's border
bounds = {'san_marino': box(outlines, ['san_marino'])}
terrain_layers = {'sm_base': base('san_marino', outlines, 14, 'TINITALY 10 m &copy; INGV, CC BY 4.0')}
add_bounds(terrain_layers, outlines)
layer_logic = {'san_marino': {'0': ['sm_base']}}

country = {'id': 'SM', 'name': 'San Marino'}
base_relief = {'layers': ['sm_base'], 'name': 'Relief', 'resolution': '10 m', 'source': 'TINITALY via Mapterhorn'}
regions = []
