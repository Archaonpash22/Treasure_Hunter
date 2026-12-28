# This module contains the terrain layer definitions and geographical bounds for Moldova.
# Checked 2026-12-28: no LiDAR found. The state geoportal has terrain models of 2020 (centre) and 2021 (south) on a 5 m
# grid, photogrammetric: large banks, old roads and ditches show, small earthworks do not. The WMS only offers
# coloured heights; the hillshade comes from a style sent along (geoserver_sld.py). North and Transnistria: 30 m.
import geoserver_sld

from ._common import GLO30, add_bounds, base, box, load_outlines

# The 37 districts (ISO 3166-2 MD-xx; geoBoundaries ADM1 after UNHCR/OCHA, CC BY 3.0 IGO; fitted to Romania's border).
outlines = load_outlines('moldova')
bounds = {'moldova': box(outlines, ['moldova'])}
# (name, share with the 5 m model in %, layers)
_S, _C = ['md_sud'], ['md_centru']
_RAIONS = {
    'MD-AN': ('Anenii Noi', 76, _C), 'MD-BA': ('Bălți', 0, []), 'MD-BS': ('Basarabeasca', 100, _S),
    'MD-BD': ('Bender', 0, []), 'MD-BR': ('Briceni', 0, []), 'MD-CA': ('Cahul', 100, _S), 'MD-CL': ('Călărași', 100, _C),
    'MD-CT': ('Cantemir', 100, _S), 'MD-CS': ('Căușeni', 100, _S + _C), 'MD-CU': ('Chișinău', 100, _C),
    'MD-CM': ('Cimișlia', 100, _S + _C), 'MD-CR': ('Criuleni', 96, _C), 'MD-DO': ('Dondușeni', 0, []),
    'MD-DR': ('Drochia', 0, []), 'MD-DU': ('Dubăsari', 51, _C), 'MD-ED': ('Edineț', 0, []), 'MD-FA': ('Fălești', 39, _C),
    'MD-FL': ('Florești', 0, []), 'MD-GA': ('Gagausien', 100, _S), 'MD-GL': ('Glodeni', 0, []),
    'MD-HI': ('Hîncești', 100, _C + _S), 'MD-IA': ('Ialoveni', 100, _C), 'MD-LE': ('Leova', 100, _S),
    'MD-NI': ('Nisporeni', 100, _C), 'MD-OC': ('Ocnița', 0, []), 'MD-OR': ('Orhei', 89, _C), 'MD-RE': ('Rezina', 0, []),
    'MD-RI': ('Rîșcani', 0, []), 'MD-SI': ('Sîngerei', 14, _C), 'MD-SD': ('Șoldănești', 0, []), 'MD-SO': ('Soroca', 0, []),
    'MD-SV': ('Ștefan Vodă', 95, _S), 'MD-ST': ('Strășeni', 100, _C), 'MD-TA': ('Taraclia', 100, _S),
    'MD-TE': ('Telenești', 49, _C), 'MD-SN': ('Transnistrien', 0, []), 'MD-UN': ('Ungheni', 100, _C),
}


def _dtm(layer, key, year):
    return {
        'url': 'https://geodata.gov.md/geoserver/DTM/wms',
        'options': {
            'clipTo': [k for k, r in _RAIONS.items() if key in r[2]], 'layers': layer, 'format': 'image/png',
            'transparent': True, 'version': '1.1.1', 'extraParams': geoserver_sld.hillshade(layer, 5),
            'grayscale': True, 'gamma': 3, 'tileSize': 512, 'retryBlank': False, 'maxZoom': 20, 'maxNativeZoom': 15,
            'attribution': f'DTM 5 m {year} &copy; AGCC / geodata.gov.md'
        }
    }


terrain_layers = {
    'md_sud': _dtm('DTM:DTM_2021_Sud', 'md_sud', 2021),
    'md_centru': _dtm('DTM:DTM_2020_centru', 'md_centru', 2020),
    'md_glo30': base('moldova', outlines),
}
add_bounds(terrain_layers, outlines)

layer_logic = {'moldova': {'12': ['md_sud', 'md_centru', 'md_glo30'], '0': ['md_glo30']}}

country = {'id': 'MD', 'name': 'Moldau'}
base_relief = {'layers': ['md_glo30'], **GLO30}
regions = [
    {'id': k, 'name': n, 'layers': layers, 'resolution': '5 m' if s > 45 else '30 m', 'lidar': False,
     'source': 'Geländemodell 2020/21 (kein LiDAR)' + ('' if s >= 95 else f' auf ~{s} %, sonst 30 m'),
     'note': 'nur Copernicus 30 m'}
    for k, (n, s, layers) in _RAIONS.items()
]
