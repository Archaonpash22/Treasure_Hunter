# This module contains the terrain layer definitions and geographical bounds for Slovenia.
# Checked 2026-10-19: the Slovenian Environment Agency (ARSO) serves a hillshade of the national 1 m
# LiDAR terrain model (LSS 2011-15) for the whole country as an ArcGIS MapServer (/export in EPSG:3857,
# no watermark, transparent outside). Mapterhorn holds the same ARSO DMR 1 m (CC BY 4.0) up to its zoom 16.
# Checked again 2026-12-28: the new CLSS scan 2023-25 (0.5 m) is live on the state's GeoHub as a finished
# picture made for archaeology by ZRC SAZU (hillshade blended with openness; buildings are included,
# vegetation is not). It exists only as tiles in the national grid EPSG:3794: grid_tiles.py redraws them.
# It replaced ARSO's picture (Lidar_hillshade_D96TM, 1 m, 2011-15), which answered 503 that day.
import json
import os

bounds = {
    "slovenia": [[45.4, 13.3], [46.9, 16.7]]
}

# The 12 statistical regions, keyed by their NUTS 3 codes SI031 .. SI044 (ISO 3166-2:SI only lists
# municipalities), and the national border as [lat, lon] rings (GURS register of spatial units, WFS
# SI.GURS.RPE:STATISTICNE_REGIJE, CC BY 4.0; regions simplified to 25 m with shared borders, the
# national outline to 100 m; two small Croatian enclaves on the Kolpa as holes).
with open(os.path.join(os.path.dirname(__file__), "slovenia_regions.json"), encoding="utf-8") as _f:
    outlines = json.load(_f)

REGIONS = ['SI031', 'SI032', 'SI033', 'SI034', 'SI035', 'SI036', 'SI037', 'SI038', 'SI041', 'SI042', 'SI043',
           'SI044']

terrain_layers = {
    # CLSS 2023-25, 0.5 m, whole country; about 0.3-0.7 s per tile (9-16 small source tiles).
    'si_clss05': {
        'type': 'grid_tiles',
        'url': 'https://geohub.gov.si/ags/rest/services/TEMELJNE_KARTE/LIDAR202325CVAT/MapServer/tile/{z}/{y}/{x}',
        'options': {
            'clipTo': REGIONS,
            'tm': [0, 15, 0.9999, 500000, -5000000],
            'gridOrigin': [-5122600, 5001100],
            'gridLevels': {level: 138718.1441029549 / 2 ** level for level in range(6, 19)},   # 18 = 0.53 m
            'tileSize': 512,
            'retryBlank': False,
            'maxZoom': 20,
            'maxNativeZoom': 18,
            'attribution': 'LiDAR 0,5 m 2023-25 &copy; ZRC SAZU / GURS (GeoHub Slovenija), CC BY 4.0'
        }
    },
    # Base: ARSO DMR 1 m via Mapterhorn (data up to Mapterhorn zoom 16 = app zoom 17), always underneath.
    'si_dmr1m': {
        'type': 'dem_terrarium',
        'url': 'https://tiles.mapterhorn.com/{z}/{x}/{y}.webp',
        'options': {
            'clipTo': ['slovenia'],
            'fallbackFor': REGIONS,
            'fallbackFrom': 99,
            'tileSize': 512,
            'retryBlank': False,
            'maxZoom': 20,
            'maxNativeZoom': 17,
            'attribution': 'DMR 1 m &copy; ARSO, CC BY 4.0, via &copy; Mapterhorn (Schummerung berechnet)'
        }
    },
}

for _info in terrain_layers.values():
    _pts = [pt for code in _info['options']['clipTo'] for ring in outlines[code] for pt in ring]
    _info['options']['bounds'] = [[round(min(p[0] for p in _pts) - 0.01, 4), round(min(p[1] for p in _pts) - 0.01, 4)],
                                  [round(max(p[0] for p in _pts) + 0.01, 4), round(max(p[1] for p in _pts) + 0.01, 4)]]

layer_logic = {
    "slovenia": {
        "10": ['si_clss05', 'si_dmr1m'],
        "0": ['si_dmr1m'],
    }
}

country = {'id': 'SI', 'name': 'Slowenien'}
base_relief = {'layers': ['si_dmr1m'], 'name': 'Grundrelief', 'resolution': '1 m', 'source': 'ARSO LiDAR via Mapterhorn'}
_CLSS = {'layers': ['si_clss05'], 'resolution': '50 cm', 'source': 'CLSS-LiDAR 2023-25, ZRC SAZU (GeoHub)'}
regions = [
    {'id': 'SI043', 'name': 'Goriška', **_CLSS},
    {'id': 'SI033', 'name': 'Koroška (Slowenisch-Kärnten)', **_CLSS},
    {'id': 'SI044', 'name': 'Küstenland-Karst', **_CLSS},
    {'id': 'SI042', 'name': 'Oberkrain (Gorenjska)', **_CLSS},
    {'id': 'SI032', 'name': 'Podravje', **_CLSS},
    {'id': 'SI031', 'name': 'Pomurje', **_CLSS},
    {'id': 'SI036', 'name': 'Posavje', **_CLSS},
    {'id': 'SI038', 'name': 'Primorska-Notranjska', **_CLSS},
    {'id': 'SI034', 'name': 'Savinjska', **_CLSS},
    {'id': 'SI037', 'name': 'Südost-Slowenien', **_CLSS},
    {'id': 'SI035', 'name': 'Zasavje', **_CLSS},
    {'id': 'SI041', 'name': 'Zentralslowenien (Ljubljana)', **_CLSS},
]
