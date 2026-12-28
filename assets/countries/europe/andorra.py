# This module contains the terrain layer definitions and geographical bounds for Andorra.
# Checked 2026-12-28: the government's LiDAR model of 2025 (0.5 m) is only offered as a download (sig.govern.ad, 74
# sheets of about 110 MB) and its legal notice allows private use only, so it is not built in. Live: the French
# LiDAR HD reaches about 8 % of the country along the northern and eastern border.
from ._common import add_bounds, base, box, load_outlines, region_ids

# The 7 parishes (ISO 3166-2 AD-02 .. AD-08; geoBoundaries 2007, public domain, coarse).
outlines = load_outlines('andorra')
bounds = {'andorra': box(outlines, ['andorra'])}
REGIONS = ['AD-02', 'AD-03', 'AD-05']   # parishes the French data reach

terrain_layers = {
    # IGN LiDAR HD 0.5 m, the same layer as in france.py.
    'ad_lidarhd': {
        'type': 'dem_wms',
        'url': 'https://data.geopf.fr/wms-r/wms',
        'options': {
            'clipTo': REGIONS, 'layers': 'IGNF_LIDAR-HD_MNT_ELEVATION.ELEVATIONGRIDCOVERAGE.LAMB93', 'version': '1.3.0',
            'demFormat': 'image/tiff', 'validRange': [-50, 4900], 'transparentNoData': True, 'tileSize': 512,
            'retryBlank': False, 'maxZoom': 20, 'maxNativeZoom': 18,
            'attribution': 'MNT LiDAR HD 0,5 m &copy; IGN, Licence Ouverte 2.0 (Schummerung berechnet)'
        }
    },
    'ad_base': base('andorra', outlines, 15, 'Höhenmodell 5-10 m'),
}
add_bounds(terrain_layers, outlines)
layer_logic = {'andorra': {'12': ['ad_lidarhd', 'ad_base'], '0': ['ad_base']}}

country = {'id': 'AD', 'name': 'Andorra'}
base_relief = {'layers': ['ad_base'], 'name': 'Grundrelief', 'resolution': '5 m', 'source': 'Mapterhorn'}
_EDGE = {'layers': ['ad_lidarhd'], 'resolution': '5 m', 'lidar': False, 'source': 'IGN LiDAR HD 0,5 m nur am Grenzrand zu Frankreich, sonst ~5 m'}
_NONE = {'layers': [], 'resolution': '5 m', 'note': 'LiDAR 0,5 m (2025) gibt es nur als Download für private Nutzung'}
regions = [
    {'id': 'AD-07', 'name': 'Andorra la Vella', **_NONE},
    {'id': 'AD-02', 'name': 'Canillo', **_EDGE},
    {'id': 'AD-03', 'name': 'Encamp (Pas de la Casa)', **_EDGE},
    {'id': 'AD-08', 'name': 'Escaldes-Engordany', **_NONE},
    {'id': 'AD-04', 'name': 'La Massana', **_NONE},
    {'id': 'AD-05', 'name': 'Ordino', **_EDGE},
    {'id': 'AD-06', 'name': 'Sant Julià de Lòria', **_NONE},
]
