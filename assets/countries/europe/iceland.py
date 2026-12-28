# This module contains the terrain layer definitions and geographical bounds for Iceland.
# Checked 2026-12-28: no open nationwide LiDAR. ÍslandsDEM (2 m, mostly from satellite stereo images, a surface model;
# the country has hardly any trees) is served as a finished hillshade. Only the WMS form works, its tile numbers
# do not follow the usual scheme.
from ._common import add_bounds, base, box, load_outlines, region_ids

# The 8 regions (landshlutar, own order numbers of the Icelandic mapping agency; coast included).
outlines = load_outlines('iceland')
bounds = {'iceland': box(outlines, ['iceland'])}
REGIONS = region_ids(outlines, 'iceland')

terrain_layers = {
    'is_dem2': {
        'url': 'https://gis.lmi.is/mapcache/web-mercator/',
        'options': {
            'clipTo': REGIONS, 'layers': 'DEM', 'format': 'image/png', 'transparent': True, 'version': '1.1.1',
            'grayscale': True, 'retryBlank': False, 'maxZoom': 20, 'maxNativeZoom': 16,
            'attribution': 'ÍslandsDEM 2 m &copy; Náttúrufræðistofnun, CC BY 4.0'
        }
    },
    'is_base': base('iceland', outlines, 13, 'ÍslandsDEM 10 m &copy; Náttúrufræðistofnun, CC BY 4.0'),
}
add_bounds(terrain_layers, outlines)

layer_logic = {'iceland': {'11': ['is_dem2', 'is_base'], '0': ['is_base']}}

country = {'id': 'IS', 'name': 'Island'}
base_relief = {'layers': ['is_base'], 'name': 'Grundrelief', 'resolution': '10 m', 'source': 'ÍslandsDEM via Mapterhorn'}
_DEM = {'layers': ['is_dem2'], 'resolution': '2 m', 'lidar': False, 'source': 'ÍslandsDEM (Satellitenmodell, kein LiDAR)'}
regions = [
    {'id': 'IS-7', 'name': 'Austurland (Osten)', **_DEM},
    {'id': 'IS-1', 'name': 'Höfuðborgarsvæðið (Reykjavík)', **_DEM},
    {'id': 'IS-6', 'name': 'Norðurland eystra (Nordosten)', **_DEM},
    {'id': 'IS-5', 'name': 'Norðurland vestra (Nordwesten)', **_DEM},
    {'id': 'IS-8', 'name': 'Suðurland (Süden)', **_DEM},
    {'id': 'IS-2', 'name': 'Suðurnes (Reykjanes)', **_DEM},
    {'id': 'IS-4', 'name': 'Vestfirðir (Westfjorde)', **_DEM},
    {'id': 'IS-3', 'name': 'Vesturland (Westen)', **_DEM},
]
