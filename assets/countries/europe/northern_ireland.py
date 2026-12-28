# This module contains the terrain layer definitions and geographical bounds for Northern Ireland.
# Checked 2026-12-28: no open nationwide LiDAR yet (a survey was contracted in 2022, nothing is published). Live are
# only the coast strip (2021, about 200 m wide) and Belfast (2006, tiles of a personal account). Download only:
# 39 archaeological sites and some river basins (opendatani.gov.uk).
from ._common import GLO30, add_bounds, base, box, load_outlines, region_ids

# The 11 districts (ISO 3166-2 GB-xxx; Office for National Statistics, December 2024, OGL v3; fitted to Ireland's border).
outlines = load_outlines('northern_ireland')
bounds = {'northern_ireland': box(outlines, ['northern_ireland'])}
COAST = ['GB-AND', 'GB-ANN', 'GB-BFS', 'GB-CCG', 'GB-DRS', 'GB-MEA', 'GB-NMD']

terrain_layers = {
    # Coloured relief, made grey; transparent away from the coast.
    'ni_coast': {
        'url': 'https://tiles-eu1.arcgis.com/kswen6BYexuc1SUk/arcgis/rest/services/Topographic_LiDAR_DTM_TPK/MapServer/tile/{z}/{y}/{x}',
        'options': {
            'clipTo': COAST, 'grayscale': True, 'retryBlank': False, 'maxZoom': 20, 'maxNativeZoom': 19,
            'attribution': 'NI 3D Coastal Survey 2021 &copy; DAERA, OGL v3'
        }
    },
    'ni_belfast': {
        'url': 'https://tiles.arcgis.com/tiles/HRuPlEcokYlz4mdz/arcgis/rest/services/Belfast_lidar_2006_dtm/MapServer/tile/{z}/{y}/{x}',
        'options': {
            'clipTo': ['GB-AND', 'GB-ANN', 'GB-BFS', 'GB-LBC'], 'grayscale': True, 'noBulk': True, 'retryBlank': False,
            'minZoom': 11, 'maxZoom': 20, 'maxNativeZoom': 18,
            'attribution': 'LiDAR Belfast 2006 (OpenDataNI, OGL), Kacheln: Queen\'s University Belfast'
        }
    },
    'ni_glo30': base('northern_ireland', outlines),
}
add_bounds(terrain_layers, outlines)

layer_logic = {'northern_ireland': {'11': ['ni_coast', 'ni_belfast', 'ni_glo30'], '0': ['ni_glo30']}}

country = {'id': 'GB-NIR', 'name': 'Nordirland'}
base_relief = {'layers': ['ni_glo30'], **GLO30}
_NONE = {'layers': [], 'note': 'kein offener LiDAR-Dienst'}
_COAST = {'layers': ['ni_coast'], 'resolution': '30 m', 'lidar': False, 'source': 'LiDAR 2021 nur an der Küste (~200 m breit), sonst 30 m'}
regions = [
    {'id': 'GB-ANN', 'name': 'Antrim and Newtownabbey', **_COAST},
    {'id': 'GB-AND', 'name': 'Ards and North Down', **_COAST},
    {'id': 'GB-ABC', 'name': 'Armagh, Banbridge and Craigavon', **_NONE},
    {'id': 'GB-BFS', 'name': 'Belfast', 'layers': ['ni_coast', 'ni_belfast'], 'resolution': '1 m',
     'source': 'LiDAR 2006 (~1 m), Küste 2021'},
    {'id': 'GB-CCG', 'name': 'Causeway Coast and Glens', **_COAST},
    {'id': 'GB-DRS', 'name': 'Derry and Strabane', **_COAST},
    {'id': 'GB-FMO', 'name': 'Fermanagh and Omagh', **_NONE},
    {'id': 'GB-LBC', 'name': 'Lisburn and Castlereagh', 'layers': ['ni_belfast'], 'resolution': '30 m',
     'source': 'LiDAR 2006 nur am Rand von Belfast, sonst 30 m'},
    {'id': 'GB-MEA', 'name': 'Mid and East Antrim', **_COAST},
    {'id': 'GB-MUL', 'name': 'Mid Ulster', **_NONE},
    {'id': 'GB-NMD', 'name': 'Newry, Mourne and Down', **_COAST},
]
