# This module contains the terrain layer definitions and geographical bounds for Gibraltar.
# Checked 2026-12-28: Gibraltar's own geoportal refuses access; Mapterhorn shows fine heights here (by the location the
# Spanish PNOA model), with a faint dot pattern and seams.
from ._common import add_bounds, box, load_outlines, mapterhorn

outlines = load_outlines('gibraltar')   # geoBoundaries ADM0, CC BY 4.0, fitted to Spain's border
bounds = {'gibraltar': box(outlines, ['gibraltar'])}

terrain_layers = {
    'gi_dtm': mapterhorn(['gibraltar'], 17, 'Höhen (vermutlich PNOA &copy; IGN España)', fallbackFor=['GI'], fallbackFrom=99),
}
add_bounds(terrain_layers, outlines)
layer_logic = {'gibraltar': {'0': ['gi_dtm']}}

country = {'id': 'GI', 'name': 'Gibraltar'}
base_relief = {'layers': ['gi_dtm'], 'name': 'Relief', 'resolution': '1 m', 'source': 'Mapterhorn (mit Bildfehlern)'}
regions = []
