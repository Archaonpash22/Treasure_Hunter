# This module contains the terrain layer definitions and geographical bounds for England.
# Checked 2026-12-28: the Environment Agency's LIDAR Composite DTM 1 m (2022) covers about 99 % of England.
# Mapterhorn holds the same data and is faster than the agency's own hillshade WMS (which shows no more detail).
# Finer flights (25/50 cm) exist only as single survey tiles for download (environment.data.gov.uk/survey).
from ._common import GLO30, add_bounds, base, box, load_outlines, mapterhorn, region_ids

# The 9 regions (Office for National Statistics, December 2024, OGL v3, contains OS data (c) Crown copyright 2024;
# simplified to 45 m together with Wales and Scotland, so that all three share the same border lines).
outlines = load_outlines('england')
bounds = {'england': box(outlines, ['england'])}
REGIONS = region_ids(outlines, 'england')

terrain_layers = {
    'en_dtm1': mapterhorn(REGIONS, 17, 'LIDAR Composite DTM 1 m 2022 &copy; Environment Agency, OGL v3', zFactor=1.5),
    'en_glo30': base('england', outlines),
}
add_bounds(terrain_layers, outlines)

layer_logic = {'england': {'9': ['en_dtm1', 'en_glo30'], '0': ['en_glo30']}}

country = {'id': 'GB-ENG', 'name': 'England'}
base_relief = {'layers': ['en_glo30'], **GLO30}
_DTM = {'layers': ['en_dtm1'], 'resolution': '1 m', 'source': 'Environment Agency LiDAR 2022 via Mapterhorn'}
regions = [
    {'id': 'ENG-EME', 'name': 'East Midlands', **_DTM},
    {'id': 'ENG-EEE', 'name': 'East of England', **_DTM},
    {'id': 'ENG-LND', 'name': 'London', **_DTM},
    {'id': 'ENG-NEE', 'name': 'North East (Hadrianswall Ost)', **_DTM},
    {'id': 'ENG-NWE', 'name': 'North West (Cumbria, Lancashire)', **_DTM},
    {'id': 'ENG-SEE', 'name': 'South East', **_DTM},
    {'id': 'ENG-SWE', 'name': 'South West (Wessex, Cornwall)', **_DTM},
    {'id': 'ENG-WME', 'name': 'West Midlands', **_DTM},
    {'id': 'ENG-YHE', 'name': 'Yorkshire and the Humber', **_DTM},
]
