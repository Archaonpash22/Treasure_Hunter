# This module contains the terrain layer definitions and geographical bounds for Romania.
# Checked 2026-10-19: ANCPI's geoportal (geoportal.ancpi.ro, with the LAKI LiDAR viewer) does not resolve;
# after the e-Terra outage of August 2026 ANCPI restarts its platforms in stages and the geoportal is not
# back yet. There is no other open live elevation service. Mapterhorn holds the ANCPI LAKI II terrain model
# 0.5 m (LiDAR 2013-17, OGL-ROU-1.0) for a block in the west, roughly west of 23.8 E between 45.2 and
# 47.6 N: Arad, Bihor and Hunedoara completely, Alba ~80 %, Cluj ~1/3, Gorj, Caraș-Severin, Timiș partly,
# small edges of Sălaj, Satu Mare, Sibiu and Vâlcea. Its grid-16 tiles (~0.8 m/px) are native, grid 17
# answers 404; a faint square grid pattern of the source shows at zoom 17. Elsewhere only Copernicus
# GLO-30 (30 m, a surface model) shows. LAKI III (2019-23, 8 more counties) is not published openly by ANCPI.
# Checked again 2026-12-28: ANCPI's geoportal is still being rebuilt. The volunteer platform RO-LiDAR (Dr. Alexandru
# Hegyi, West University of Timișoara) shows ANCPI's models as public tiles: LAKI III 0.5 m for four counties
# and the national terrain model for the rest. It is non-commercial and forbids heavy automated use, so its
# layers are left out of the offline download ('noBulk'); no licence is stated on the tiles.
import json
import os

bounds = {
    "romania": [[43.6, 20.25], [48.3, 29.75]]
}

# Counties (județe, ISO 3166-2 RO-AB .. RO-VN), Bucharest (RO-B) and the national border as [lat, lon]
# rings (ANCPI via OCHA COD-AB Romania, HDX, boundaries of 09.03.2022, CC BY-IGO; counties simplified to
# 50 m with shared borders, the national outline (their union) to 100 m; Bucharest is a hole ring in Ilfov).
with open(os.path.join(os.path.dirname(__file__), "romania_regions.json"), encoding="utf-8") as _f:
    outlines = json.load(_f)

REGIONS = ['RO-AB', 'RO-AG', 'RO-AR', 'RO-B', 'RO-BC', 'RO-BH', 'RO-BN', 'RO-BR', 'RO-BT', 'RO-BV', 'RO-BZ',
           'RO-CJ', 'RO-CL', 'RO-CS', 'RO-CT', 'RO-CV', 'RO-DB', 'RO-DJ', 'RO-GJ', 'RO-GL', 'RO-GR', 'RO-HD',
           'RO-HR', 'RO-IF', 'RO-IL', 'RO-IS', 'RO-MH', 'RO-MM', 'RO-MS', 'RO-NT', 'RO-OT', 'RO-PH', 'RO-SB',
           'RO-SJ', 'RO-SM', 'RO-SV', 'RO-TL', 'RO-TM', 'RO-TR', 'RO-VL', 'RO-VN', 'RO-VS']
LAKI_REGIONS = ['RO-AB', 'RO-AR', 'RO-BH', 'RO-CJ', 'RO-CS', 'RO-GJ', 'RO-HD', 'RO-SB', 'RO-SJ', 'RO-SM', 'RO-TM',
                'RO-VL']   # counties with LAKI II 0.5 m in Mapterhorn
_MT = 'https://tiles.mapterhorn.com/{z}/{x}/{y}.webp'

terrain_layers = {
    # LAKI II 0.5 m via Mapterhorn; outside the LiDAR block the tiles answer 404 and the base shows.
    'ro_laki': {
        'type': 'dem_terrarium',
        'url': _MT,
        'options': {
            'clipTo': LAKI_REGIONS, 'transparentNoData': True, 'tileSize': 512, 'retryBlank': False,
            'maxZoom': 20, 'maxNativeZoom': 17,
            'attribution': 'LAKI II MNT 0,5 m &copy; ANCPI, OGL-ROU-1.0 via &copy; Mapterhorn (Schummerung berechnet)'
        }
    },
    # Base: Copernicus GLO-30 (30 m) via Mapterhorn, up to grid 12 (= zoom 13), always underneath.
    'ro_glo30': {
        'type': 'dem_terrarium',
        'url': _MT,
        'options': {
            'clipTo': ['romania'], 'fallbackFor': REGIONS, 'fallbackFrom': 99, 'tileSize': 512,
            'retryBlank': False, 'maxZoom': 20, 'maxNativeZoom': 13,
            'attribution': 'Copernicus GLO-30 &copy; DLR/Airbus via &copy; Mapterhorn (Schummerung berechnet)'
        }
    },
}

_ROLIDAR = 'https://tiles.arcgis.com/tiles/wCvLzGFkz06gCfBg/arcgis/rest/services/'


def _rolidar(service, codes, max_native, attribution):
    """Finished hillshade (EPSG:3857 tiles) of the volunteer platform RO-LiDAR."""
    return {
        'url': _ROLIDAR + service + '/MapServer/tile/{z}/{y}/{x}',
        'options': {
            'clipTo': codes, 'grayscale': True, 'fillShadows': True, 'noBulk': True, 'retryBlank': False,
            'maxZoom': 20, 'maxNativeZoom': max_native,
            'attribution': attribution + ' &copy; ANCPI; Schummerung &copy; RO-LiDAR, A. Hegyi (UVT Timișoara)'
        }
    }


# LAKI III 0.5 m (flown 2019-23) for four counties; the national model MNT in nominal grids of 1, 2 and 5 m for
# the others. The grid says little about the source: 1 m is mostly real LiDAR (nearly everywhere in Botoșani,
# Iași, Vaslui, Galați, Bucharest), 2 m a patchwork, 5 m mostly contour data; still far better than GLO-30.
terrain_layers.update({
    'ro_cs05': _rolidar('CS_917', ['RO-CS'], 17, 'LAKI III 0,5 m'),
    'ro_mh05': _rolidar('MH', ['RO-MH'], 17, 'LAKI III 0,5 m'),
    'ro_gj05': _rolidar('GJ_917', ['RO-GJ'], 17, 'LAKI III 0,5 m'),
    'ro_dj05': _rolidar('DJ', ['RO-DJ'], 17, 'LAKI III 0,5 m'),
    'ro_mnt1': _rolidar('1m', [
        'RO-AG', 'RO-B', 'RO-BC', 'RO-BT', 'RO-CL', 'RO-DB', 'RO-GL', 'RO-GR', 'RO-IF', 'RO-IS', 'RO-NT',
        'RO-OT', 'RO-SV', 'RO-TR', 'RO-VL', 'RO-VN', 'RO-VS'], 16, 'MNT 1 m'),
    'ro_mnt2': _rolidar('Ro2m', [
        'RO-AB', 'RO-AG', 'RO-BC', 'RO-BR', 'RO-BT', 'RO-BV', 'RO-BZ', 'RO-CJ', 'RO-CL', 'RO-CT', 'RO-DB',
        'RO-GL', 'RO-GR', 'RO-IF', 'RO-IL', 'RO-IS', 'RO-NT', 'RO-OT', 'RO-PH', 'RO-SB', 'RO-SJ', 'RO-SM',
        'RO-SV', 'RO-TL', 'RO-TM', 'RO-TR', 'RO-VL', 'RO-VN'], 16, 'MNT 2 m'),
    'ro_mnt5': _rolidar('Ro5m', [
        'RO-AG', 'RO-BC', 'RO-BN', 'RO-BR', 'RO-BV', 'RO-BZ', 'RO-CJ', 'RO-CL', 'RO-CT', 'RO-CV', 'RO-DB',
        'RO-GR', 'RO-HR', 'RO-IL', 'RO-MM', 'RO-MS', 'RO-NT', 'RO-OT', 'RO-PH', 'RO-SB', 'RO-SJ', 'RO-SM',
        'RO-SV', 'RO-TL', 'RO-TM', 'RO-TR', 'RO-VN'], 15, 'MNT 5 m'),
})

for _info in terrain_layers.values():
    _pts = [pt for code in _info['options']['clipTo'] for ring in outlines[code] for pt in ring]
    _info['options']['bounds'] = [[round(min(p[0] for p in _pts) - 0.01, 4), round(min(p[1] for p in _pts) - 0.01, 4)],
                                  [round(max(p[0] for p in _pts) + 0.01, 4), round(max(p[1] for p in _pts) + 0.01, 4)]]

layer_logic = {
    "romania": {
        "9": ['ro_laki', 'ro_cs05', 'ro_mh05', 'ro_gj05', 'ro_dj05', 'ro_mnt1', 'ro_mnt2', 'ro_mnt5', 'ro_glo30'],
        "8": ['ro_laki', 'ro_glo30'],
        "0": ['ro_glo30'],
    }
}

country = {'id': 'RO', 'name': 'Rumänien'}
base_relief = {'layers': ['ro_glo30'], 'name': 'Grundrelief', 'resolution': '30 m', 'source': 'Copernicus via Mapterhorn'}
regions = [
    {'id': 'RO-AB', 'name': 'Alba (Weißenburg)', 'layers': ['ro_laki', 'ro_mnt2'], 'resolution': '50 cm',
     'source': 'LAKI II auf ~80 %, im Osten Geländemodell 2 m (RO-LiDAR)'},
    {'id': 'RO-AR', 'name': 'Arad', 'layers': ['ro_laki'], 'resolution': '50 cm',
     'source': 'ANCPI LAKI II (LiDAR 2013-17) via Mapterhorn'},
    {'id': 'RO-AG', 'name': 'Argeș', 'layers': ['ro_mnt1', 'ro_mnt2', 'ro_mnt5'], 'resolution': '1 m',
     'source': '1 m auf 50 %, 2 m auf 40 %, sonst 5 m (ANCPI-Geländemodell, RO-LiDAR; nur zum Teil echtes LiDAR)'},
    {'id': 'RO-BC', 'name': 'Bacău', 'layers': ['ro_mnt1', 'ro_mnt2', 'ro_mnt5'], 'resolution': '2 m',
     'source': '1 m auf 24 %, 2 m auf 45 %, sonst 5 m (ANCPI-Geländemodell, RO-LiDAR; nur zum Teil echtes LiDAR)'},
    {'id': 'RO-BH', 'name': 'Bihor', 'layers': ['ro_laki'], 'resolution': '50 cm',
     'source': 'ANCPI LAKI II (LiDAR 2013-17) via Mapterhorn'},
    {'id': 'RO-BN', 'name': 'Bistrița-Năsăud (Bistritz-Nassod)', 'layers': ['ro_mnt5'], 'resolution': '5 m',
     'source': '5 m (ANCPI-Geländemodell, RO-LiDAR; nur zum Teil echtes LiDAR)'},
    {'id': 'RO-BT', 'name': 'Botoșani', 'layers': ['ro_mnt1', 'ro_mnt2'], 'resolution': '1 m',
     'source': 'ANCPI-Geländemodell 1 m (überwiegend LiDAR), Bild von RO-LiDAR'},
    {'id': 'RO-BR', 'name': 'Brăila', 'layers': ['ro_mnt2', 'ro_mnt5'], 'resolution': '5 m',
     'source': '2 m auf 45 %, sonst 5 m (ANCPI-Geländemodell, RO-LiDAR; nur zum Teil echtes LiDAR)'},
    {'id': 'RO-BV', 'name': 'Brașov (Kronstadt)', 'layers': ['ro_mnt2', 'ro_mnt5'], 'resolution': '5 m',
     'source': '2 m auf 15 %, sonst 5 m (ANCPI-Geländemodell, RO-LiDAR; nur zum Teil echtes LiDAR)'},
    {'id': 'RO-B', 'name': 'Bukarest', 'layers': ['ro_mnt1'], 'resolution': '1 m',
     'source': 'ANCPI-Geländemodell 1 m (überwiegend LiDAR), Bild von RO-LiDAR'},
    {'id': 'RO-BZ', 'name': 'Buzău', 'layers': ['ro_mnt2', 'ro_mnt5'], 'resolution': '2 m',
     'source': '2 m auf 54 %, sonst 5 m (ANCPI-Geländemodell, RO-LiDAR; nur zum Teil echtes LiDAR)'},
    {'id': 'RO-CL', 'name': 'Călărași', 'layers': ['ro_mnt1', 'ro_mnt2', 'ro_mnt5'], 'resolution': '5 m',
     'source': '1 m auf 10 %, 2 m auf 39 %, sonst 5 m (ANCPI-Geländemodell, RO-LiDAR; nur zum Teil echtes LiDAR)'},
    {'id': 'RO-CS', 'name': 'Caraș-Severin', 'layers': ['ro_laki', 'ro_cs05'], 'resolution': '50 cm',
     'source': 'ANCPI LAKI III (LiDAR 2019-23), Bild von RO-LiDAR'},
    {'id': 'RO-CJ', 'name': 'Cluj (Klausenburg)', 'layers': ['ro_laki', 'ro_mnt2', 'ro_mnt5'], 'resolution': '5 m',
     'source': 'LAKI II am Rand; 2 m auf 19 %, sonst 5 m (ANCPI-Geländemodell, RO-LiDAR; nur zum Teil echtes LiDAR)'},
    {'id': 'RO-CT', 'name': 'Constanța (Konstanza)', 'layers': ['ro_mnt2', 'ro_mnt5'], 'resolution': '5 m',
     'source': '2 m auf 15 %, sonst 5 m (ANCPI-Geländemodell, RO-LiDAR; nur zum Teil echtes LiDAR)'},
    {'id': 'RO-CV', 'name': 'Covasna', 'layers': ['ro_mnt5'], 'resolution': '5 m',
     'source': '5 m (ANCPI-Geländemodell, RO-LiDAR; nur zum Teil echtes LiDAR)'},
    {'id': 'RO-DB', 'name': 'Dâmbovița', 'layers': ['ro_mnt1', 'ro_mnt2', 'ro_mnt5'], 'resolution': '2 m',
     'source': '1 m auf 26 %, 2 m auf 70 %, sonst 5 m (ANCPI-Geländemodell, RO-LiDAR; nur zum Teil echtes LiDAR)'},
    {'id': 'RO-DJ', 'name': 'Dolj', 'layers': ['ro_dj05'], 'resolution': '50 cm',
     'source': 'ANCPI LAKI III (LiDAR 2019-23), Bild von RO-LiDAR'},
    {'id': 'RO-GL', 'name': 'Galați', 'layers': ['ro_mnt1', 'ro_mnt2'], 'resolution': '1 m',
     'source': '1 m auf 79 %, 2 m auf 21 % (ANCPI-Geländemodell, RO-LiDAR; nur zum Teil echtes LiDAR)'},
    {'id': 'RO-GR', 'name': 'Giurgiu', 'layers': ['ro_mnt1', 'ro_mnt2', 'ro_mnt5'], 'resolution': '2 m',
     'source': '1 m auf 38 %, 2 m auf 34 %, sonst 5 m (ANCPI-Geländemodell, RO-LiDAR; nur zum Teil echtes LiDAR)'},
    {'id': 'RO-GJ', 'name': 'Gorj', 'layers': ['ro_laki', 'ro_gj05'], 'resolution': '50 cm',
     'source': 'ANCPI LAKI III (LiDAR 2019-23), Bild von RO-LiDAR'},
    {'id': 'RO-HR', 'name': 'Harghita', 'layers': ['ro_mnt5'], 'resolution': '5 m',
     'source': '5 m (ANCPI-Geländemodell, RO-LiDAR; nur zum Teil echtes LiDAR)'},
    {'id': 'RO-HD', 'name': 'Hunedoara (Eisenmarkt)', 'layers': ['ro_laki'], 'resolution': '50 cm',
     'source': 'ANCPI LAKI II (LiDAR 2013-17) via Mapterhorn'},
    {'id': 'RO-IL', 'name': 'Ialomița', 'layers': ['ro_mnt2', 'ro_mnt5'], 'resolution': '5 m',
     'source': '2 m auf 35 %, sonst 5 m (ANCPI-Geländemodell, RO-LiDAR; nur zum Teil echtes LiDAR)'},
    {'id': 'RO-IS', 'name': 'Iași', 'layers': ['ro_mnt1', 'ro_mnt2'], 'resolution': '1 m',
     'source': 'ANCPI-Geländemodell 1 m (überwiegend LiDAR), Bild von RO-LiDAR'},
    {'id': 'RO-IF', 'name': 'Ilfov', 'layers': ['ro_mnt1', 'ro_mnt2'], 'resolution': '1 m',
     'source': '1 m auf 56 %, 2 m auf 44 % (ANCPI-Geländemodell, RO-LiDAR; nur zum Teil echtes LiDAR)'},
    {'id': 'RO-MM', 'name': 'Maramureș (Marmarosch)', 'layers': ['ro_mnt5'], 'resolution': '5 m',
     'source': '5 m (ANCPI-Geländemodell, RO-LiDAR; nur zum Teil echtes LiDAR)'},
    {'id': 'RO-MH', 'name': 'Mehedinți', 'layers': ['ro_mh05'], 'resolution': '50 cm',
     'source': 'ANCPI LAKI III (LiDAR 2019-23), Bild von RO-LiDAR'},
    {'id': 'RO-MS', 'name': 'Mureș (Mieresch)', 'layers': ['ro_mnt5'], 'resolution': '5 m',
     'source': '5 m (ANCPI-Geländemodell, RO-LiDAR; nur zum Teil echtes LiDAR)'},
    {'id': 'RO-NT', 'name': 'Neamț', 'layers': ['ro_mnt1', 'ro_mnt2', 'ro_mnt5'], 'resolution': '2 m',
     'source': '1 m auf 6 %, 2 m auf 50 %, sonst 5 m (ANCPI-Geländemodell, RO-LiDAR; nur zum Teil echtes LiDAR)'},
    {'id': 'RO-OT', 'name': 'Olt', 'layers': ['ro_mnt1', 'ro_mnt2', 'ro_mnt5'], 'resolution': '1 m',
     'source': '1 m auf 42 %, 2 m auf 49 %, sonst 5 m (ANCPI-Geländemodell, RO-LiDAR; nur zum Teil echtes LiDAR)'},
    {'id': 'RO-PH', 'name': 'Prahova', 'layers': ['ro_mnt2', 'ro_mnt5'], 'resolution': '2 m',
     'source': '2 m auf 93 %, sonst 5 m (ANCPI-Geländemodell, RO-LiDAR; nur zum Teil echtes LiDAR)'},
    {'id': 'RO-SJ', 'name': 'Sălaj', 'layers': ['ro_laki', 'ro_mnt2', 'ro_mnt5'], 'resolution': '5 m',
     'source': 'LAKI II am Rand; 2 m auf 27 %, sonst 5 m (ANCPI-Geländemodell, RO-LiDAR; nur zum Teil echtes LiDAR)'},
    {'id': 'RO-SM', 'name': 'Satu Mare (Sathmar)', 'layers': ['ro_laki', 'ro_mnt2', 'ro_mnt5'], 'resolution': '5 m',
     'source': 'LAKI II am Rand; 2 m auf 2 %, sonst 5 m (ANCPI-Geländemodell, RO-LiDAR; nur zum Teil echtes LiDAR)'},
    {'id': 'RO-SB', 'name': 'Sibiu (Hermannstadt)', 'layers': ['ro_laki', 'ro_mnt2', 'ro_mnt5'], 'resolution': '5 m',
     'source': 'LAKI II am Rand; 2 m auf 31 %, sonst 5 m (ANCPI-Geländemodell, RO-LiDAR; nur zum Teil echtes LiDAR)'},
    {'id': 'RO-SV', 'name': 'Suceava', 'layers': ['ro_mnt1', 'ro_mnt2', 'ro_mnt5'], 'resolution': '5 m',
     'source': '1 m auf 4 %, 2 m auf 34 %, sonst 5 m (ANCPI-Geländemodell, RO-LiDAR; nur zum Teil echtes LiDAR)'},
    {'id': 'RO-TR', 'name': 'Teleorman', 'layers': ['ro_mnt1', 'ro_mnt2', 'ro_mnt5'], 'resolution': '2 m',
     'source': '1 m auf 3 %, 2 m auf 79 %, sonst 5 m (ANCPI-Geländemodell, RO-LiDAR; nur zum Teil echtes LiDAR)'},
    {'id': 'RO-TM', 'name': 'Timiș (Temesch)', 'layers': ['ro_laki', 'ro_mnt2', 'ro_mnt5'], 'resolution': '5 m',
     'source': 'LAKI II am Rand; 2 m auf 20 %, sonst 5 m (ANCPI-Geländemodell, RO-LiDAR; nur zum Teil echtes LiDAR)'},
    {'id': 'RO-TL', 'name': 'Tulcea', 'layers': ['ro_mnt2', 'ro_mnt5'], 'resolution': '5 m',
     'source': '2 m auf 8 %, sonst 5 m (ANCPI-Geländemodell, RO-LiDAR; nur zum Teil echtes LiDAR)'},
    {'id': 'RO-VL', 'name': 'Vâlcea', 'layers': ['ro_laki', 'ro_mnt1', 'ro_mnt2'], 'resolution': '1 m',
     'source': 'LAKI II am Rand; 1 m auf 47 %, 2 m auf 52 % (ANCPI-Geländemodell, RO-LiDAR; nur zum Teil echtes LiDAR)'},
    {'id': 'RO-VS', 'name': 'Vaslui', 'layers': ['ro_mnt1'], 'resolution': '1 m',
     'source': 'ANCPI-Geländemodell 1 m (überwiegend LiDAR), Bild von RO-LiDAR'},
    {'id': 'RO-VN', 'name': 'Vrancea', 'layers': ['ro_mnt1', 'ro_mnt2', 'ro_mnt5'], 'resolution': '2 m',
     'source': '1 m auf 27 %, 2 m auf 25 %, sonst 5 m (ANCPI-Geländemodell, RO-LiDAR; nur zum Teil echtes LiDAR)'},
]
