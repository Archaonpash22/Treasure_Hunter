# This module contains the terrain layer definitions and geographical bounds for Monaco.
# Checked 2026-12-28: the French LiDAR HD covers it at 0.5 m.
from ._common import add_bounds, base, box, load_outlines

outlines = load_outlines('monaco')   # geoBoundaries ADM0 (OpenStreetMap 2017), ODbL, fitted to France's border
bounds = {'monaco': box(outlines, ['monaco'])}
REGIONS = ['MC']

terrain_layers = {
    # IGN LiDAR HD 0.5 m, the same layer as in france.py.
    'mc_lidarhd': {
        'type': 'dem_wms',
        'url': 'https://data.geopf.fr/wms-r/wms',
        'options': {
            'clipTo': REGIONS, 'layers': 'IGNF_LIDAR-HD_MNT_ELEVATION.ELEVATIONGRIDCOVERAGE.LAMB93', 'version': '1.3.0',
            'demFormat': 'image/tiff', 'validRange': [-50, 4900], 'transparentNoData': True, 'tileSize': 512,
            'retryBlank': False, 'maxZoom': 20, 'maxNativeZoom': 18,
            'attribution': 'MNT LiDAR HD 0,5 m &copy; IGN, Licence Ouverte 2.0 (Schummerung berechnet)'
        }
    },
    'mc_base': base('monaco', outlines, 17, 'MNT LiDAR HD &copy; IGN, Licence Ouverte 2.0'),
}
add_bounds(terrain_layers, outlines)
layer_logic = {'monaco': {'12': ['mc_lidarhd', 'mc_base'], '0': ['mc_base']}}

country = {'id': 'MC', 'name': 'Monaco'}
base_relief = {'layers': ['mc_base'], 'name': 'Grundrelief', 'resolution': '1 m', 'source': 'IGN via Mapterhorn'}
regions = [{'id': 'MC', 'name': 'Monaco (Stadt)', 'layers': ['mc_lidarhd'], 'resolution': '50 cm', 'source': 'IGN LiDAR HD'}]
