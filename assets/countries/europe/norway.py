# This module contains the terrain layer definitions and geographical bounds for Norway.
# Checked 2026-12-28: Kartverket's hoydedata.no serves every laser project of the country, best first (0.25 / 0.5 /
# 1 m), as one ImageServer with a finished hillshade; no key, 0.3-0.6 s per tile (up to 3 s at zoom 18), transparent
# outside. Practically the whole country is at 0.5 m or finer. Mapterhorn holds a coarser copy (base).
from ._common import add_bounds, base, box, load_outlines, region_ids

# The 15 counties (fylker, Kartverket numbers), clipped to the coast (robhop/fylker-og-kommuner after Kartverket, CC BY 4.0).
outlines = load_outlines('norway')
bounds = {'norway': box(outlines, ['norway'])}
REGIONS = region_ids(outlines, 'norway')

terrain_layers = {
    'no_dtm': {
        'type': 'arcgis_image',
        'url': 'https://hoydedata.no/arcgis/rest/services/DTM/ImageServer',
        'options': {
            'clipTo': REGIONS, 'renderingRule': {'rasterFunction': 'skyggerelieff'}, 'imageFormat': 'png',
            'tileSize': 512, 'retryBlank': False, 'grayscale': True, 'stretch': [164, 2, 178],   # flat ground is grey 164
            'maxZoom': 20, 'maxNativeZoom': 19,
            'attribution': 'LiDAR DTM 0,25-1 m &copy; Kartverket, hoydedata.no, CC BY 4.0'
        }
    },
    'no_base': base('norway', outlines, 16, 'DTM &copy; Kartverket, CC BY 4.0'),
}
add_bounds(terrain_layers, outlines)

layer_logic = {'norway': {'12': ['no_dtm', 'no_base'], '0': ['no_base']}}

country = {'id': 'NO', 'name': 'Norwegen'}
base_relief = {'layers': ['no_base'], 'name': 'Grundrelief', 'resolution': '2 m', 'source': 'Kartverket via Mapterhorn'}
# (name, share of the county flown at 0.25 m in %, by project outlines); the rest is 0.5 m.
_COUNTIES = {
    'NO-42': ('Agder', 55), 'NO-32': ('Akershus', 86), 'NO-33': ('Buskerud', 70), 'NO-56': ('Finnmark', 5),
    'NO-34': ('Innlandet', 51), 'NO-15': ('Møre og Romsdal', 26), 'NO-18': ('Nordland', 9), 'NO-03': ('Oslo', 100),
    'NO-31': ('Østfold', 100), 'NO-11': ('Rogaland', 56), 'NO-40': ('Telemark', 47), 'NO-55': ('Troms', 7),
    'NO-50': ('Trøndelag', 25), 'NO-39': ('Vestfold', 100), 'NO-46': ('Vestland', 31),
}
regions = [{'id': k, 'name': n, 'layers': ['no_dtm'], 'resolution': '25 cm' if s >= 50 else '50 cm',
            'source': 'Kartverket LiDAR, ' + ('0,25 m überall' if s == 100 else f'0,25 m auf ~{s} %, sonst 0,5 m')}
           for k, (n, s) in _COUNTIES.items()]
