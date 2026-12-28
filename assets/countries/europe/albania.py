# This module contains the terrain layer definitions and geographical bounds for Albania.
# Checked 2026-12-28: the state geoportal (ASIG) shows the hillshade of the national terrain model (LiDAR 2015-17, bare
# earth, 2 m seen) for the whole country. Its tiles are complete only in the national grid EPSG:6870 and only down
# to 1.4 m per pixel: grid_tiles.py redraws them. No licence is stated.
from ._common import GLO30, add_bounds, base, box, load_outlines, region_ids

# The 12 counties (qarqe, ISO 3166-2 AL-01 .. AL-12; OpenStreetMap contributors, ODbL).
outlines = load_outlines('albania')
bounds = {'albania': box(outlines, ['albania'])}
REGIONS = region_ids(outlines, 'albania')

terrain_layers = {
    'al_dtm2': {
        'type': 'grid_tiles',
        'url': 'https://geoportal.asig.gov.al/service/wmts?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&LAYER=Dtm_2015:'
               'Hillshade_2015_group&STYLE=&FORMAT=image/png&TILEMATRIXSET=EPSG:6870&TILEMATRIX=EPSG:6870:{z}'
               '&TILEROW={y}&TILECOL={x}',
        'options': {
            'clipTo': REGIONS, 'tm': [0, 20, 1.0, 500000, 0], 'gridOrigin': [399527.739, 4736536.304],
            'gridLevels': {2: 140, 3: 70, 4: 28, 5: 14, 6: 7, 7: 2.8, 8: 1.4},
            'tileSize': 512, 'retryBlank': False, 'maxZoom': 20, 'maxNativeZoom': 17,
            'attribution': 'LiDAR DTM 2015-17 &copy; ASIG (geoportal.asig.gov.al)'
        }
    },
    'al_glo30': base('albania', outlines),
}
add_bounds(terrain_layers, outlines)

layer_logic = {'albania': {'11': ['al_dtm2', 'al_glo30'], '0': ['al_glo30']}}

country = {'id': 'AL', 'name': 'Albanien'}
base_relief = {'layers': ['al_glo30'], **GLO30}
_NAMES = {'AL-01': 'Berat', 'AL-09': 'Dibra', 'AL-02': 'Durrës', 'AL-03': 'Elbasan', 'AL-04': 'Fier (Apollonia, Byllis)',
          'AL-05': 'Gjirokastra', 'AL-06': 'Korça', 'AL-07': 'Kukës', 'AL-08': 'Lezha', 'AL-10': 'Shkodra',
          'AL-11': 'Tirana', 'AL-12': 'Vlora (Butrint)'}
regions = [{'id': k, 'name': n, 'layers': ['al_dtm2'], 'resolution': '2 m', 'source': 'ASIG LiDAR-DTM 2015-17'}
           for k, n in _NAMES.items()]
