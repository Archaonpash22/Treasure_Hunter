# This module contains the terrain layer definitions and geographical bounds for Wales.
# Checked 2026-12-28: the Welsh Government's national LiDAR DTM 1 m (flown 2020-23) covers the whole country;
# Mapterhorn is built from the official file, there is no better live service.
from ._common import GLO30, add_bounds, base, box, load_outlines, mapterhorn, region_ids

# The 22 principal areas (ISO 3166-2 GB-xxx; Office for National Statistics, December 2024, OGL v3).
outlines = load_outlines('wales')
bounds = {'wales': box(outlines, ['wales'])}
REGIONS = region_ids(outlines, 'wales')

terrain_layers = {
    'wa_dtm1': mapterhorn(REGIONS, 17, 'LiDAR DTM 1 m 2020-23 &copy; Welsh Government / NRW, OGL v3'),
    'wa_glo30': base('wales', outlines),
}
add_bounds(terrain_layers, outlines)

layer_logic = {'wales': {'9': ['wa_dtm1', 'wa_glo30'], '0': ['wa_glo30']}}

country = {'id': 'GB-WLS', 'name': 'Wales'}
base_relief = {'layers': ['wa_glo30'], **GLO30}
_NAMES = {
    'GB-AGY': 'Anglesey (Ynys Môn)', 'GB-BGW': 'Blaenau Gwent', 'GB-BGE': 'Bridgend', 'GB-CAY': 'Caerphilly',
    'GB-CRF': 'Cardiff', 'GB-CMN': 'Carmarthenshire', 'GB-CGN': 'Ceredigion', 'GB-CWY': 'Conwy',
    'GB-DEN': 'Denbighshire', 'GB-FLN': 'Flintshire', 'GB-GWN': 'Gwynedd (Snowdonia)', 'GB-MTY': 'Merthyr Tydfil',
    'GB-MON': 'Monmouthshire', 'GB-NTL': 'Neath Port Talbot', 'GB-NWP': 'Newport (Caerleon)',
    'GB-PEM': 'Pembrokeshire', 'GB-POW': 'Powys', 'GB-RCT': 'Rhondda Cynon Taf', 'GB-SWA': 'Swansea',
    'GB-TOF': 'Torfaen', 'GB-VGL': 'Vale of Glamorgan', 'GB-WRX': 'Wrexham',
}
regions = [{'id': k, 'name': n, 'layers': ['wa_dtm1'], 'resolution': '1 m',
            'source': 'Welsh Government LiDAR 2020-23 via Mapterhorn'} for k, n in _NAMES.items()]
