# This module contains the terrain layer definitions and geographical bounds for Jersey.
# Checked 2026-12-28: finished hillshade (0.5 m, LiDAR 2020, bare earth) of the Jersey Historic Environment Record.
# The service states no restrictions, but the website's terms forbid commercial copying and redistribution: no
# offline mass download ('noBulk').
from ._common import GLO30, add_bounds, base, box, load_outlines

outlines = load_outlines('jersey')   # geoBoundaries ADM0, CC BY 4.0
bounds = {'jersey': box(outlines, ['jersey'])}

terrain_layers = {
    'je_dtm05': {
        'url': 'https://her.jerseyheritage.org/geoserver/arches_map_layers/wms',
        'options': {
            'clipTo': ['JE'], 'layers': 'arches_map_layers:HSComp315_0_45_compressed', 'format': 'image/png',
            'transparent': True, 'version': '1.1.1', 'noBulk': True, 'tileSize': 512, 'retryBlank': False,
            'maxZoom': 20, 'maxNativeZoom': 18,
            'attribution': 'LiDAR 0,5 m 2020 &copy; Jersey Heritage, Historic Environment Record'
        }
    },
    'je_glo30': base('jersey', outlines),
}
add_bounds(terrain_layers, outlines)

layer_logic = {'jersey': {'11': ['je_dtm05', 'je_glo30'], '0': ['je_glo30']}}

country = {'id': 'JE', 'name': 'Jersey'}
base_relief = {'layers': ['je_glo30'], **GLO30}
regions = [{'id': 'JE', 'name': 'Jersey (Insel)', 'layers': ['je_dtm05'], 'resolution': '50 cm',
            'source': 'Jersey Heritage, LiDAR 2020'}]
