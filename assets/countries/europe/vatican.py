# This module contains the terrain layer definitions and geographical bounds for the Vatican City.
# Checked 2026-12-28: no LiDAR found; TINITALY (10 m) via Mapterhorn is the best open model.
from ._common import add_bounds, base, box, load_outlines

outlines = load_outlines('vatican')   # geoBoundaries ADM0, public domain, fitted to Italy's border
bounds = {'vatican': box(outlines, ['vatican'])}
terrain_layers = {'va_base': base('vatican', outlines, 14, 'TINITALY 10 m &copy; INGV, CC BY 4.0')}
add_bounds(terrain_layers, outlines)
layer_logic = {'vatican': {'0': ['va_base']}}

country = {'id': 'VA', 'name': 'Vatikanstadt'}
base_relief = {'layers': ['va_base'], 'name': 'Relief', 'resolution': '10 m', 'source': 'TINITALY via Mapterhorn'}
regions = []
