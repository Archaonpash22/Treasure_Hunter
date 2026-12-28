# This module contains the terrain layer definitions and geographical bounds for Hungary.
# Checked 2026-12-27: Hungary has no open 1 m / 0.5 m LiDAR terrain model. Lechner Tudásközpont sells the
# national DDM 5 m (from 1:10 000 contours) and LiDAR heights (5 m, Veszprém only, flown 2024); its free LiDAR
# version is 25 m, Veszprém only. Mapterhorn has no Hungarian source; the neighbours' LiDAR in its tiles
# reaches only about 1 km across the border (sampled), beyond that they enlarge 30 m data.
# Openly (CC BY 4.0, INSPIRE HVD) Lechner publishes the heights of the national DDM 25 m as WCS: bare ground,
# not LiDAR. It is the base relief; Copernicus GLO-30 (30 m surface model: forests and buildings included)
# serves the overview zooms, where 25 m makes no difference.
#
# Along the Austrian border (checked 2026-12-28) Austria's models reach into Hungary: BEV 1 m LiDAR about 250 m deep
# (1.4 km at most) and Burgenland's 5 m model about 500 m to 2 km. Sopron town, Fertod and Koszeg town lie outside.
# The outlines HU-GS-RAND, HU-VA-RAND and HU-ZA-RAND hold exactly that strip (BEV edition 2024-09-15 plus the map
# sheets of Burgenland within 500 m of the border); beyond it Mapterhorn only enlarges 30 m data.
import json
import os

bounds = {
    "hungary": [[45.7, 16.1], [48.6, 22.9]]
}

# Counties (vármegyék, ISO 3166-2 HU-BA .. HU-ZA), Budapest (HU-BU) and the national border as [lat, lon]
# rings (Lechner Tudásközpont, INSPIRE Administrative Units 2025, valid from 01.09.2025, WFS
# geoserver/AU.2025, CC BY 4.0; counties simplified to 50 m with shared borders, the national outline
# (their union) to 100 m; Budapest is a hole ring in Pest).
with open(os.path.join(os.path.dirname(__file__), "hungary_regions.json"), encoding="utf-8") as _f:
    outlines = json.load(_f)

REGIONS = ['HU-BA', 'HU-BE', 'HU-BK', 'HU-BU', 'HU-BZ', 'HU-CS', 'HU-FE', 'HU-GS', 'HU-HB', 'HU-HE', 'HU-JN',
           'HU-KE', 'HU-NO', 'HU-PE', 'HU-SO', 'HU-SZ', 'HU-TO', 'HU-VA', 'HU-VE', 'HU-ZA']

terrain_layers = {
    # Base from zoom 11: Lechner DDM 25 m, bare ground (WCS heights, hillshade computed locally). 13 m per pixel
    # at zoom 13, enlarged above. Asked for in the national grid EOV (eov.py): the
    # server's own Web Mercator answers are distorted at the edges and ten times bigger.
    'hu_ddm25': {
        'type': 'dem_wcs',
        'url': 'https://inspire.lechnerkozpont.hu/geoserver/ows',
        'options': {
            'clipTo': ['hungary'],
            'fallbackFor': REGIONS,
            'fallbackFrom': 99,
            'grid': 'eov',
            'coverage': 'EL.DEM25__EL.DEM25',
            'demResolution': 25,
            'validRange': [0, 1100],
            'transparentNoData': True,
            'tileSize': 512,
            'retryBlank': False,
            'maxZoom': 20,
            'maxNativeZoom': 13,
            'attribution': 'DDM 25 m &copy; Lechner Tudásközpont, CC BY 4.0 (Schummerung berechnet)'
        }
    },
    # Overview: Copernicus GLO-30 (30 m) via Mapterhorn, up to grid 12 (= zoom 13), enlarged above.
    'hu_glo30': {
        'type': 'dem_terrarium',
        'url': 'https://tiles.mapterhorn.com/{z}/{x}/{y}.webp',
        'options': {
            'clipTo': ['hungary'],
            'fallbackFor': REGIONS,
            'fallbackFrom': 99,
            'tileSize': 512,
            'retryBlank': False,
            'maxZoom': 20,
            'maxNativeZoom': 13,
            'attribution': 'Copernicus GLO-30 &copy; DLR/Airbus via &copy; Mapterhorn (Schummerung berechnet)'
        }
    },
}

_STRIP = [c for c in ('HU-GS', 'HU-VA', 'HU-ZA') if c + '-RAND' in outlines]
for _code in _STRIP:
    terrain_layers['hu_rand_' + _code[3:].lower()] = {
        'type': 'dem_terrarium',
        'url': 'https://tiles.mapterhorn.com/{z}/{x}/{y}.webp',
        'options': {
            'clipTo': [_code + '-RAND'], 'tileSize': 512, 'retryBlank': False, 'maxZoom': 20, 'maxNativeZoom': 17,
            'attribution': 'LiDAR 1 m / 5 m &copy; BEV, Land Burgenland, CC BY 4.0 via &copy; Mapterhorn (Schummerung berechnet)'
        }
    }

for _info in terrain_layers.values():
    _pts = [pt for code in _info['options']['clipTo'] for ring in outlines[code] for pt in ring]
    _info['options']['bounds'] = [[round(min(p[0] for p in _pts) - 0.01, 4), round(min(p[1] for p in _pts) - 0.01, 4)],
                                  [round(max(p[0] for p in _pts) + 0.01, 4), round(max(p[1] for p in _pts) + 0.01, 4)]]

layer_logic = {
    "hungary": {
        "0": ['hu_glo30'],
        "11": ['hu_ddm25', 'hu_glo30'],
        "13": ['hu_rand_' + c[3:].lower() for c in _STRIP] + ['hu_ddm25', 'hu_glo30'],
    }
}

country = {'id': 'HU', 'name': 'Ungarn'}
base_relief = {'layers': ['hu_ddm25', 'hu_glo30'], 'name': 'Grundrelief', 'resolution': '25 m', 'source': 'Lechner DDM 25, kein LiDAR'}
_NONE = {'layers': [], 'resolution': '25 m', 'source': 'nur Lechner DDM 25',
         'note': 'kein offenes 1-m-LiDAR (Lechner verkauft DDM 5 m und LiDAR)'}
_BORDER = 'LiDAR 1 m / 5 m nur im Streifen an der Grenze zum Burgenland (~0,5 km), sonst Lechner DDM 25'
regions = [
    {'id': 'HU-BK', 'name': 'Bács-Kiskun', **_NONE},
    {'id': 'HU-BA', 'name': 'Baranya (Branau)', **_NONE},
    {'id': 'HU-BE', 'name': 'Békés', **_NONE},
    {'id': 'HU-BZ', 'name': 'Borsod-Abaúj-Zemplén', **_NONE},
    {'id': 'HU-BU', 'name': 'Budapest', **_NONE},
    {'id': 'HU-CS', 'name': 'Csongrád-Csanád', **_NONE},
    {'id': 'HU-FE', 'name': 'Fejér (Weißenburg)', **_NONE},
    {'id': 'HU-GS', 'name': 'Győr-Moson-Sopron (Raab-Wieselburg-Ödenburg)', 'layers': ['hu_rand_gs'], 'resolution': '25 m', 'lidar': False,
     'source': _BORDER},
    {'id': 'HU-HB', 'name': 'Hajdú-Bihar', **_NONE},
    {'id': 'HU-HE', 'name': 'Heves', **_NONE},
    {'id': 'HU-JN', 'name': 'Jász-Nagykun-Szolnok', **_NONE},
    {'id': 'HU-KE', 'name': 'Komárom-Esztergom (Komorn-Gran)', **_NONE},
    {'id': 'HU-NO', 'name': 'Nógrád (Neograd)', **_NONE},
    {'id': 'HU-PE', 'name': 'Pest', **_NONE},
    {'id': 'HU-SO', 'name': 'Somogy (Schomodei)', **_NONE},
    {'id': 'HU-SZ', 'name': 'Szabolcs-Szatmár-Bereg', **_NONE},
    {'id': 'HU-TO', 'name': 'Tolna (Tolnau)', **_NONE},
    {'id': 'HU-VA', 'name': 'Vas (Eisenburg)', 'layers': ['hu_rand_va'], 'resolution': '25 m', 'lidar': False,
     'source': _BORDER},
    {'id': 'HU-VE', 'name': 'Veszprém (Wesprim)', **_NONE},
    {'id': 'HU-ZA', 'name': 'Zala (Sala)', **_NONE},
]
